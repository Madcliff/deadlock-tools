using System;
using System.Linq;
using System.Collections.Generic;
using Mono.Cecil;
using Mono.Cecil.Cil;

static class MergePrototype
{
    static void CopyAttrs(ICustomAttributeProvider from, ICustomAttributeProvider to, ModuleDefinition target)
    {
        foreach (var ca in from.CustomAttributes)
        {
            // The game's own attributes (FullSerializer's fsObject, fsProperty) must point at the merged DLL's types,
            // because the game looks them up by type.
            var local = FindType(target, ca.AttributeType.FullName);
            var constructor = local == null ? target.ImportReference(ca.Constructor)
                : local.Methods.Single(m => m.IsConstructor && !m.IsStatic && m.Parameters.Count == ca.Constructor.Parameters.Count &&
                    m.Parameters.Zip(ca.Constructor.Parameters, (x, y) => x.ParameterType.FullName == y.ParameterType.FullName).All(same => same));
            var copy = new CustomAttribute(constructor);
            foreach (var a in ca.ConstructorArguments)
                copy.ConstructorArguments.Add(AttrArgument(a, target));
            foreach (var a in ca.Fields)
                copy.Fields.Add(new CustomAttributeNamedArgument(a.Name, AttrArgument(a.Argument, target)));
            foreach (var a in ca.Properties)
                copy.Properties.Add(new CustomAttributeNamedArgument(a.Name, AttrArgument(a.Argument, target)));
            to.CustomAttributes.Add(copy);
        }
    }

    static CustomAttributeArgument AttrArgument(CustomAttributeArgument argument, ModuleDefinition target)
    {
        TypeReference type = FindType(target, argument.Type.FullName);
        return new CustomAttributeArgument(type ?? target.ImportReference(argument.Type), argument.Value);
    }

    static bool IsHudModule(string name)
    {
        return name == "CustomCampaignRefit" || name == "CustomVortexCrushModule" || name == "CustomMissileScreenModule" || name == "CustomArmourRepairDroneModule" || name == "CustomInstantPlatingModule" || name == "CustomEmpPulseModule" || name == "CustomTargetedEmpModule" || name == "CustomBattleHud" || name == "CustomArmourRepairModule" || name == "CustomModuleSubsystems";
    }

    static string MethodName(MethodReference method, TypeDefinition sourceType, ModuleDefinition target)
    {
        if (sourceType.Name != "CustomInstantPlatingAction" && sourceType.Name != "CustomEmpPulseAction" && sourceType.Name != "CustomTargetedEmpAction" && sourceType.Name != "CustomArmourRepairDroneAction" && sourceType.Name != "CustomVortexCrushAction" && sourceType.Name != "CustomMissileScreenAction") return method.Name;
        var property = sourceType.Properties.FirstOrDefault(p => p.GetMethod != null && p.GetMethod.Name == method.Name);
        if (property == null) return method.Name;
        return target.Types.Single(t => t.Name == "ActionBase").Properties
            .Single(p => p.Name == property.Name).GetMethod.Name;
    }

    static TypeReference ImportType(TypeReference type, ModuleDefinition target, TypeDefinition sourceType, TypeDefinition destType)
    {
        if (type.FullName == sourceType.FullName) return destType;
        var localType = FindType(target, type.FullName);
        if (localType != null) return localType;
        if (IsHudModule(type.FullName))
        {
            var merged = target.Types.FirstOrDefault(t => t.FullName == type.FullName);
            if (merged != null) return merged;
        }
        if (type is GenericInstanceType gi)
        {
            var copy = new GenericInstanceType(ImportType(gi.ElementType, target, sourceType, destType));
            foreach (var arg in gi.GenericArguments) copy.GenericArguments.Add(ImportType(arg, target, sourceType, destType));
            return copy;
        }
        if (type is ArrayType ar) return new ArrayType(ImportType(ar.ElementType, target, sourceType, destType), ar.Rank);
        if (type is ByReferenceType br) return new ByReferenceType(ImportType(br.ElementType, target, sourceType, destType));
        if (type is PointerType pt) return new PointerType(ImportType(pt.ElementType, target, sourceType, destType));
        return target.ImportReference(type);
    }

    static TypeDefinition FindType(ModuleDefinition module, string fullName)
    {
        foreach (var type in module.Types)
        {
            if (type.FullName == fullName) return type;
            var nested = FindNestedType(type, fullName);
            if (nested != null) return nested;
        }
        return null;
    }

    static TypeDefinition FindNestedType(TypeDefinition parent, string fullName)
    {
        foreach (var type in parent.NestedTypes)
        {
            if (type.FullName == fullName) return type;
            var nested = FindNestedType(type, fullName);
            if (nested != null) return nested;
        }
        return null;
    }

    static MethodReference ImportMethod(MethodReference method, ModuleDefinition target, TypeDefinition sourceType, TypeDefinition destType)
    {
        if (method.DeclaringType.FullName == sourceType.FullName)
        {
            var match = destType.Methods.FirstOrDefault(m => m.Name == MethodName(method, sourceType, target) && m.Parameters.Count == method.Parameters.Count);
            if (match != null) return match;
        }
        if (IsHudModule(method.DeclaringType.FullName) && method.DeclaringType.FullName != sourceType.FullName)
        {
            var mergedModule = target.Types.Single(t => t.FullName == method.DeclaringType.FullName);
            return mergedModule.Methods.Single(m => m.Name == method.Name && m.Parameters.Count == method.Parameters.Count);
        }
        if (method is GenericInstanceMethod gm)
        {
            var element = ImportMethod(gm.ElementMethod, target, sourceType, destType);
            var copy = new GenericInstanceMethod(element);
            foreach (var arg in gm.GenericArguments) copy.GenericArguments.Add(ImportType(arg, target, sourceType, destType));
            return copy;
        }
        return target.ImportReference(method);
    }

    static void FixMissileSalvoCancellation(ModuleDefinition module)
    {
        var executor = module.Types.Single(t => t.Name == "MOJBPAOMBKP");
        var cancel = executor.Methods.Single(m => m.Name == "Cancel");
        if (cancel.Body.Instructions.Any(i => i.Operand is MethodReference call &&
            call.DeclaringType.Name == "ShipInfo" && call.Name == "SetFiringMissiles"))
            return;
        if (cancel.Body.Instructions.Count != 1 || cancel.Body.Instructions[0].OpCode != OpCodes.Ret)
            throw new InvalidOperationException("unexpected missile executor cancellation body");

        var tick = executor.Methods.Single(m => m.Name == "Tick");
        var complete = tick.Body.Instructions.Single(i => i.Operand is MethodReference call &&
            call.DeclaringType.Name == executor.Name && call.Name == "set_Complete");
        var finish = tick.Body.Instructions.SkipWhile(i => i != complete.Previous.Previous)
            .TakeWhile(i => i.OpCode != OpCodes.Ret).ToList();
        if (!finish.Any(i => i.Operand is MethodReference call &&
            call.DeclaringType.Name == "ShipInfo" && call.Name == "SetFiringMissiles"))
            throw new InvalidOperationException("could not find the missile executor completion path");

        // Finish unfinished salvos exactly as Tick does, without launching the remaining missiles.
        var il = cancel.Body.GetILProcessor();
        var ret = cancel.Body.Instructions[0];
        il.InsertBefore(ret, Instruction.Create(OpCodes.Ldarg_0));
        il.InsertBefore(ret, Instruction.Create(OpCodes.Call, executor.Methods.Single(m => m.Name == "get_Complete")));
        il.InsertBefore(ret, Instruction.Create(OpCodes.Brtrue, ret));
        foreach (var source in finish)
        {
            if (source.Operand is Instruction || source.Operand is Instruction[] ||
                source.Operand is VariableDefinition || source.Operand is ParameterDefinition)
                throw new InvalidOperationException("missile executor completion depends on Tick state");
            var instruction = Instruction.Create(OpCodes.Nop);
            instruction.OpCode = source.OpCode;
            instruction.Operand = source.Operand;
            il.InsertBefore(ret, instruction);
        }
        Console.WriteLine("Release unfinished missile salvo slots at round end");
    }

    static void FitMercurySalvoToRound(ModuleDefinition module)
    {
        var executor = module.Types.Single(t => t.Name == "MOJBPAOMBKP");
        if (executor.Methods.Any(m => m.Name == "FitMercurySalvoDelay")) return;

        var launch = executor.Methods.Single(m => m.Name == "HNJIGCHJDII");
        var delayStore = launch.Body.Instructions.Single(i => i.OpCode == OpCodes.Stfld &&
            i.Previous.Operand is FieldReference field && field.Name == "DelayBetweenMissilesInTicks");
        var ship = module.Types.Single(t => t.Name == "ShipInfo");
        var simulation = module.Types.Single(t => t.FullName == "BlackLab.WEGO.BattleSimulation");
        var roundLength = simulation.Methods.Single(m => m.Name == "get_TicksPerRound");
        var tick = simulation.Methods.Single(m => m.Name == "get_TickNo");
        var battle = module.Types.Single(t => t.Name == "BattleManager");
        var delay = new MethodDefinition("FitMercurySalvoDelay",
            MethodAttributes.Private | MethodAttributes.Static, module.TypeSystem.Int32);
        delay.Parameters.Add(new ParameterDefinition("normalDelay", ParameterAttributes.None, module.TypeSystem.Int32));
        delay.Parameters.Add(new ParameterDefinition("salvo", ParameterAttributes.None, executor));
        executor.Methods.Add(delay);
        var il = delay.Body.GetILProcessor();
        var unchanged = Instruction.Create(OpCodes.Ldarg_0);
        var remaining = new VariableDefinition(module.TypeSystem.Int32);
        delay.Body.Variables.Add(remaining);
        // This runs after a missile launches, before the executor decrements its shot count.
        // The current tick is already used, leaving roundLength - 1 - currentTick for future launches.
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Call, executor.Methods.Single(m => m.Name == "get_Ship")),
            Instruction.Create(OpCodes.Ldfld, ship.Fields.Single(f => f.Name == "ShipType")),
            Instruction.Create(OpCodes.Ldc_I4, 206), // ColonialBattleshipMercuryMK2
            Instruction.Create(OpCodes.Bne_Un, unchanged),
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Ldfld, executor.Fields.Single(f => f.Name == "DAMIFMGEHDL")),
            Instruction.Create(OpCodes.Ldc_I4_1),
            Instruction.Create(OpCodes.Sub),
            Instruction.Create(OpCodes.Stloc, remaining),
            Instruction.Create(OpCodes.Ldloc, remaining),
            Instruction.Create(OpCodes.Ldc_I4_0),
            Instruction.Create(OpCodes.Ble, unchanged),
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Ldfld, executor.Fields.Single(f => f.Name == "MOFBMPAEICL")),
            Instruction.Create(OpCodes.Callvirt, battle.Methods.Single(m => m.Name == "get_BattleSimulation")),
            Instruction.Create(OpCodes.Callvirt, roundLength),
            Instruction.Create(OpCodes.Ldc_I4_1),
            Instruction.Create(OpCodes.Sub),
            Instruction.Create(OpCodes.Call, tick),
            Instruction.Create(OpCodes.Sub),
            Instruction.Create(OpCodes.Ldloc, remaining),
            Instruction.Create(OpCodes.Div),
            Instruction.Create(OpCodes.Ldc_I4_1),
            Instruction.Create(OpCodes.Call, module.ImportReference(typeof(Math).GetMethod("Max", new[] { typeof(int), typeof(int) }))),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Call, module.ImportReference(typeof(Math).GetMethod("Min", new[] { typeof(int), typeof(int) }))),
            Instruction.Create(OpCodes.Ret),
            unchanged,
            Instruction.Create(OpCodes.Ret)
        })
            il.Append(instruction);

        var launchIl = launch.Body.GetILProcessor();
        launchIl.InsertBefore(delayStore, Instruction.Create(OpCodes.Ldarg_0));
        launchIl.InsertBefore(delayStore, Instruction.Create(OpCodes.Call, delay));
        // The insertion extends branches crossing the delay assignment.
        var longBranches = typeof(OpCodes).GetFields().Where(f => f.FieldType == typeof(OpCode))
            .Select(f => (OpCode)f.GetValue(null)).Where(op => op.OperandType == OperandType.InlineBrTarget)
            .ToDictionary(op => op.Name);
        foreach (var branch in launch.Body.Instructions.Where(i => i.OpCode.OperandType == OperandType.ShortInlineBrTarget))
            branch.OpCode = longBranches[branch.OpCode.Name.Substring(0, branch.OpCode.Name.Length - 2)];
        Console.WriteLine("Fit Mercury Mk II salvo cadence to remaining round ticks");
    }

    static void InjectMagazineCapacityHooks(ModuleDefinition module, TypeDefinition capacityType)
    {
        var shipInfo = module.Types.Single(t => t.Name == "ShipInfo");
        var scale = capacityType.Methods.Single(m => m.Name == "GetScaledCapacity" && m.Parameters.Count == 2);
        var tableCapacityField = "MaxMissiles";
        var statusCapacityField = "MEJKBAJFDPN";

        // Scale the native starting count before it is stored or preloaded.
        var configure = shipInfo.Methods.Single(m => m.Name == "ConfigureMunitions" && m.Parameters.Count == 1);
        var startingCount = configure.Body.Instructions.Single(i => i.Operand is MethodReference mr &&
            mr.DeclaringType.Name == "KBHEGPGCPJC" && mr.Name == "LBNDAJFKHML");
        var configureIl = configure.Body.GetILProcessor();
        var loadOwner = Instruction.Create(OpCodes.Ldarg_0);
        configureIl.InsertAfter(startingCount, loadOwner);
        configureIl.InsertAfter(loadOwner, Instruction.Create(OpCodes.Call,
            capacityType.Methods.Single(m => m.Name == "ScaleStartingCount")));
        configure.Body.MaxStackSize = Math.Max(configure.Body.MaxStackSize, 5);

        var resupply = shipInfo.Methods.Single(m => m.Name == "ResupplyMunitions" && m.Parameters.Count == 2);
        if (resupply.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
                                                mr.DeclaringType.FullName == capacityType.FullName && mr.Name == scale.Name))
            throw new InvalidOperationException("magazine capacity hook already exists in ResupplyMunitions");
        var resupplySites = resupply.Body.Instructions
            .Where(i => i.OpCode == OpCodes.Ldfld && i.Operand is FieldReference fr && fr.Name == tableCapacityField)
            .ToList();
        if (resupplySites.Count != 1)
            throw new InvalidOperationException("expected one vanilla MaxMissiles read in ShipInfo.ResupplyMunitions; found " + resupplySites.Count);
        var resupplyStore = resupplySites[0].Next;
        if (resupplyStore == null)
            throw new InvalidOperationException("unexpected IL after MaxMissiles read in ResupplyMunitions");
        VariableDefinition resupplyLocal = resupplyStore.Operand as VariableDefinition;
        if (resupplyLocal == null)
        {
            int index = resupplyStore.OpCode == OpCodes.Stloc_0 ? 0 : resupplyStore.OpCode == OpCodes.Stloc_1 ? 1 :
                resupplyStore.OpCode == OpCodes.Stloc_2 ? 2 : resupplyStore.OpCode == OpCodes.Stloc_3 ? 3 : -1;
            if (index >= 0 && index < resupply.Body.Variables.Count) resupplyLocal = resupply.Body.Variables[index];
        }
        if (resupplyLocal == null)
            throw new InvalidOperationException("MaxMissiles is not stored in an expected local variable");
        var resupplyIl = resupply.Body.GetILProcessor();
        resupplyIl.InsertAfter(resupplyStore, Instruction.Create(OpCodes.Ldarg_0));
        resupplyIl.InsertAfter(resupplyStore.Next, Instruction.Create(OpCodes.Ldloc, resupplyLocal));
        resupplyIl.InsertAfter(resupplyStore.Next.Next, Instruction.Create(OpCodes.Call, scale));
        resupplyIl.InsertAfter(resupplyStore.Next.Next.Next, Instruction.Create(OpCodes.Stloc, resupplyLocal));

        var status = shipInfo.Methods.Single(m => m.Name == "GetMunitionsSlotStatusData" && m.Parameters.Count == 0);
        if (status.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
                                              mr.DeclaringType.FullName == capacityType.FullName && mr.Name == scale.Name))
            throw new InvalidOperationException("magazine capacity hook already exists in GetMunitionsSlotStatusData");
        var statusSites = status.Body.Instructions
            .Where(i => i.OpCode == OpCodes.Stfld && i.Operand is FieldReference fr && fr.Name == statusCapacityField)
            .ToList();
        if (statusSites.Count != 1)
            throw new InvalidOperationException("expected one munition-slot max assignment; found " + statusSites.Count);

        var scaledLocal = new VariableDefinition(module.TypeSystem.Int32);
        status.Body.Variables.Add(scaledLocal);
        var statusIl = status.Body.GetILProcessor();
        var cursor = statusSites[0];
        var statusField = (FieldReference)statusSites[0].Operand;
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldloc_0),
            Instruction.Create(OpCodes.Ldloc_1),
            Instruction.Create(OpCodes.Ldelema, module.ImportReference(statusField.DeclaringType)),
            Instruction.Create(OpCodes.Ldfld, statusField),
            Instruction.Create(OpCodes.Call, scale),
            Instruction.Create(OpCodes.Stloc, scaledLocal),
            Instruction.Create(OpCodes.Ldloc_0),
            Instruction.Create(OpCodes.Ldloc_1),
            Instruction.Create(OpCodes.Ldelema, module.ImportReference(statusField.DeclaringType)),
            Instruction.Create(OpCodes.Ldloc, scaledLocal),
            Instruction.Create(OpCodes.Stfld, statusField)
        }) {
            statusIl.InsertAfter(cursor, instruction);
            cursor = instruction;
        }
        var preview = capacityType.Methods.Single(m => m.Name == "LoadoutStats");
        var slotWidget = module.Types.Single(t => t.Name == "SlotInfoWidget");
        var details = slotWidget.Methods.Where(m => m.HasBody &&
            m.Body.Instructions.Any(i => i.Operand is MethodReference call &&
                call.DeclaringType.Name == "KBHEGPGCPJC" && call.Name == "BLKEABPKDLM")).ToList();
        if (details.Count == 0) throw new InvalidOperationException("munition loadout details hook not found");
        foreach (var method in details)
        {
            var render = method.Body.Instructions.Single(i => i.Operand is MethodReference call &&
                call.DeclaringType.Name == "KBHEGPGCPJC" && call.Name == "BLKEABPKDLM");
            var il = method.Body.GetILProcessor();
            il.InsertBefore(render, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(render, Instruction.Create(OpCodes.Call, preview));
        }
        Console.WriteLine("Injected per-ship magazine capacity into battle setup, resupply, slot status and loadout details");
    }

    static void InjectRepairBaySlotHooks(ModuleDefinition module, TypeDefinition slotSupport)
    {
        var helper = slotSupport.Methods.Single(m => m.Name == "GetModuleForAction" && m.Parameters.Count == 1);
        var actionType = module.Types.Single(t => t.Name == "TurnaroundRepairBayAction");
        var actionBase = module.Types.Single(t => t.Name == "ActionBase");
        var radialPosition = actionBase.Methods.Single(m => m.Name == "get_RadialMenuPosition" && m.Parameters.Count == 0);
        var shortcutKey = actionType.Methods.Single(m => m.Name == "get_ShortcutKey" && m.Parameters.Count == 0);
        var shortcutBody = new MethodBody(shortcutKey) { InitLocals = false, MaxStackSize = 2 };
        shortcutKey.Body = shortcutBody;
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Ldarg_0));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Call, radialPosition));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Ldc_I4_4));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Sub));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Ldc_I4_S, (sbyte)60));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Add));
        shortcutBody.Instructions.Add(Instruction.Create(OpCodes.Ret));

        var actionAwake = actionType.Methods.Single(m => m.Name == "NMGOMKJNIIA" && m.Parameters.Count == 0);
        var moduleStore = actionAwake.Body.Instructions
            .Single(i => i.OpCode == OpCodes.Stfld && i.Operand is FieldReference fr && fr.Name == "BJJNCHAFLIN");
        var callGet = moduleStore.Previous;
        var shipFieldLoad = callGet == null ? null : callGet.Previous;
        var actionLoad = shipFieldLoad == null ? null : shipFieldLoad.Previous;
        var receiverLoad = actionLoad == null ? null : actionLoad.Previous;
        if (callGet == null || callGet.OpCode != OpCodes.Callvirt || shipFieldLoad.OpCode != OpCodes.Ldfld ||
            actionLoad.OpCode != OpCodes.Ldarg_0 || receiverLoad.OpCode != OpCodes.Ldarg_0)
            throw new InvalidOperationException("unexpected TurnaroundRepairBayAction module-binding IL");
        shipFieldLoad.OpCode = OpCodes.Call;
        shipFieldLoad.Operand = helper;
        actionAwake.Body.GetILProcessor().Remove(callGet);

        var panel = module.Types.Single(t => t.Name == "ShipInfoPanel");
        var refresh = slotSupport.Methods.Single(m => m.Name == "Refresh" && m.Parameters.Count == 3);
        var selectedShip = panel.Fields.Single(f => f.FieldType.Name == "ShipInfo" && f.Name == "ECPOPMDBACP");
        var templateButton = panel.Fields.Single(f => f.Name == "repairBaySlotButton");
        var update = panel.Methods.Single(m => m.Name == "NHHEIBGBHPE" && m.Parameters.Count == 0);
        var retSites = update.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToList();
        if (retSites.Count == 0) throw new InvalidOperationException("ShipInfoPanel update method has no return site");
        var il = update.Body.GetILProcessor();
        foreach (var ret in retSites)
        {
            // Keep branches aimed at the original return on the refresh path.
            ret.OpCode = OpCodes.Ldarg_0;
            var cursor = ret;
            foreach (var instruction in new[] {
                Instruction.Create(OpCodes.Ldarg_0),
                Instruction.Create(OpCodes.Ldfld, selectedShip),
                Instruction.Create(OpCodes.Ldarg_0),
                Instruction.Create(OpCodes.Ldfld, templateButton),
                Instruction.Create(OpCodes.Call, refresh),
                Instruction.Create(OpCodes.Ret)
            }) {
                il.InsertAfter(cursor, instruction);
                cursor = instruction;
            }
        }
        Console.WriteLine("Injected indexed repair shortcuts, action-to-module binding, and dynamic native slot buttons");
    }

    static void InjectBattleHud(ModuleDefinition module, TypeDefinition helper)
    {
        var panel = module.Types.Single(t => t.Name == "ShipInfoPanel");
        var action = module.Types.Single(t => t.Name == "HullRepairAction");
        var visible = action.Methods.Single(m => m.Name == "get_VisibleInShipInfoPanel");
        var visibleIl = visible.Body.GetILProcessor();
        visible.Body.Instructions.Clear();
        visibleIl.Append(Instruction.Create(OpCodes.Ldarg_0));
        visibleIl.Append(Instruction.Create(OpCodes.Call, helper.Methods.Single(m => m.Name == "HullRepairAsAbility")));
        visibleIl.Append(Instruction.Create(OpCodes.Ret));

        var hideIcon = helper.Methods.Single(m => m.Name == "HideHullRepairIcon");
        foreach (var method in panel.Methods.Where(m => m.HasBody && m.Body.Instructions.Any(i =>
            i.Operand is MethodReference call && call.Name == "UpdateInfo" &&
            call.DeclaringType.Name == "RepairHullDronesSlotButton")))
        {
            var lookup = method.Body.Instructions.Single(i =>
                i.Operand is MethodReference call && call.Name == "UpdateInfo" &&
                call.DeclaringType.Name == "RepairHullDronesSlotButton");
            var previous = method.Body.Instructions.TakeWhile(i => i != lookup).Last(i =>
                i.Operand is MethodReference call && call.Name == "get_HideInMenu");
            previous.OpCode = OpCodes.Call;
            previous.Operand = hideIcon;
        }

        // Ability buttons: after every ShipInfoPanel method that assigns actions to its command buttons, let
        // CustomBattleHud.FitCommandButtons switch them to two columns when one would not fit on screen.
        var fit = helper.Methods.Single(m => m.Name == "FitCommandButtons");
        int fitted = 0;
        foreach (var method in panel.Methods.Where(m => m.HasBody && m.Body.Instructions.Any(i =>
                     (i.OpCode == OpCodes.Call || i.OpCode == OpCodes.Callvirt) && i.Operand is MethodReference r &&
                     r.Name == "set_AttachedAction" && r.DeclaringType.Name == "ShipInfoPanelCommandButtonWidget")).ToList())
        {
            var fitIl = method.Body.GetILProcessor();
            foreach (var ret in method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToArray())
            {
                ret.OpCode = OpCodes.Nop;
                var loadThis = Instruction.Create(OpCodes.Ldarg_0);
                var call = Instruction.Create(OpCodes.Call, fit);
                fitIl.InsertAfter(ret, loadThis);
                fitIl.InsertAfter(loadThis, call);
                fitIl.InsertAfter(call, Instruction.Create(OpCodes.Ret));
            }
            fitted++;
        }
        if (fitted == 0) throw new InvalidOperationException("no ShipInfoPanel method assigns command button actions");
        Console.WriteLine("Fit ability buttons to the screen in " + fitted + " ShipInfoPanel method(s)");
        var show = panel.Methods.Single(m => m.Name == "CGEOMHHFFDI");
        var refresh = helper.Methods.Single(m => m.Name == "RefreshRepairCard");
        var fields = new[] { "ECPOPMDBACP", "regenerativeHullResinWidget", "MOFBMPAEICL" }
            .Select(name => panel.Fields.Single(f => f.Name == name)).ToArray();
        var il = show.Body.GetILProcessor();
        foreach (var ret in show.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToArray())
        {
            ret.OpCode = OpCodes.Nop;
            var cursor = ret;
            foreach (var field in fields)
            {
                var loadThis = Instruction.Create(OpCodes.Ldarg_0);
                var loadField = Instruction.Create(OpCodes.Ldfld, field);
                il.InsertAfter(cursor, loadThis);
                il.InsertAfter(loadThis, loadField);
                cursor = loadField;
            }
            var call = Instruction.Create(OpCodes.Call, refresh);
            il.InsertAfter(cursor, call);
            il.InsertAfter(call, Instruction.Create(OpCodes.Ret));
        }
    }

    static void InjectSkirmishFleetCap(ModuleDefinition module, TypeDefinition helper)
    {
        var mpDataTables = module.Types.Single(t => t.Name == "MPDataTables");
        var include32k = helper.Methods.Single(m => m.Name == "IncludeLargeCaps" && m.Parameters.Count == 1);
        foreach (var name in new[] { "GetFleetPointOptionsPvP", "GetFleetPointOptionsCoOp" })
        {
            var getter = mpDataTables.Methods.Single(m => m.Name == name && m.Parameters.Count == 0);
            if (getter.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
                                                   mr.DeclaringType.FullName == helper.FullName && mr.Name == include32k.Name))
                continue;
            var returns = getter.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToList();
            if (returns.Count != 1)
                throw new InvalidOperationException("unexpected return layout in MPDataTables." + name);
            getter.Body.GetILProcessor().InsertBefore(returns[0], Instruction.Create(OpCodes.Call, include32k));
            getter.Body.MaxStackSize = Math.Max(getter.Body.MaxStackSize, 1);
        }
        Console.WriteLine("Added the extra fleet-cap choices (default 32,000 and 64,000) to skirmish PvP and co-op option lists");

        // Ships per skirmish / multiplayer fleet: every read of SkirmishDataTables.maxShips (its three getters) is
        // followed by CustomSkirmishFleetCap.MaxShips(value), which swaps in the configured count when one is set.
        var maxShips = helper.Methods.Single(m => m.Name == "MaxShips" && m.Parameters.Count == 1);
        var skirmish = module.Types.Single(t => t.Name == "SkirmishDataTables");
        int reads = 0;
        foreach (var method in skirmish.Methods.Where(m => m.HasBody))
        {
            var il = method.Body.GetILProcessor();
            foreach (var ins in method.Body.Instructions.ToList())
                if (ins.OpCode == OpCodes.Ldfld && ins.Operand is FieldReference f && f.Name == "maxShips" &&
                    !(ins.Next != null && ins.Next.OpCode == OpCodes.Call && ins.Next.Operand is MethodReference n && n.Name == maxShips.Name))
                { il.InsertAfter(ins, Instruction.Create(OpCodes.Call, maxShips)); reads++; }
        }
        if (reads == 0) throw new InvalidOperationException("no SkirmishDataTables.maxShips reads found");
        Console.WriteLine("Routed skirmish ships-per-fleet through CustomSkirmishFleetCap (" + reads + " read(s))");

        // Capital ships per campaign fleet: every read of FleetInfo.MaxShips (battle queue, fleet panels, FleetGroup)
        // is followed by CustomSkirmishFleetCap.CampaignMaxShips(value).
        var campaignShips = helper.Methods.Single(m => m.Name == "CampaignMaxShips" && m.Parameters.Count == 1);
        int campaignReads = 0;
        foreach (var type in module.Types.SelectMany(t => new[] { t }.Concat(t.NestedTypes)))
        {
            if (type.FullName == helper.FullName) continue;
            foreach (var method in type.Methods.Where(m => m.HasBody))
            {
                var il = method.Body.GetILProcessor();
                foreach (var ins in method.Body.Instructions.ToList())
                    if (ins.OpCode == OpCodes.Ldfld && ins.Operand is FieldReference f && f.Name == "MaxShips" &&
                        f.DeclaringType.Name == "FleetInfo" &&
                        !(ins.Next != null && ins.Next.OpCode == OpCodes.Call && ins.Next.Operand is MethodReference n && n.Name == campaignShips.Name))
                    { il.InsertAfter(ins, Instruction.Create(OpCodes.Call, campaignShips)); campaignReads++; }
            }
        }
        if (campaignReads == 0) throw new InvalidOperationException("no FleetInfo.MaxShips reads found");
        Console.WriteLine("Routed campaign capital ships-per-fleet through CustomSkirmishFleetCap (" + campaignReads + " read(s))");
    }

    static void InjectCommanderTyliumHook(ModuleDefinition module, TypeDefinition helper)
    {
        var warRoom = module.Types.Single(t => t.Name == "WarRoomManager");
        var turn = warRoom.Methods.Single(m => m.Name == "GEADKOADLMP" && !m.HasParameters);
        if (turn.Body.Instructions.Any(i => i.Operand is MethodReference call &&
            call.DeclaringType.FullName == helper.FullName && call.Name == "GrantTurnTylium")) return;
        var income = turn.Body.Instructions.Single(i => i.Operand is MethodReference method && method.Name == "FECLJNGMEJD");
        var activeCampaign = turn.Body.Instructions.Select(i => i.Operand).OfType<MethodReference>()
            .First(m => m.Name == "get_ActiveCampaign");
        var grant = helper.Methods.Single(m => m.Name == "GrantTurnTylium");
        var turnIl = turn.Body.GetILProcessor();
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, warRoom.Fields.Single(f => f.Name == "BOKNMFEININ")),
            Instruction.Create(OpCodes.Callvirt, activeCampaign),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, warRoom.Fields.Single(f => f.Name == "CEILEDCDDKD")),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, warRoom.Fields.Single(f => f.Name == "GDCOIGHFCAL")),
            Instruction.Create(OpCodes.Call, grant)
        })
        {
            turnIl.InsertAfter(income, instruction);
            income = instruction;
        }
        Console.WriteLine("Hooked officer Tylium into the campaign turn income report");
    }

    /// <summary>Campaigns that limit FTL range only accept a neighbouring node in
    /// WarRoomInputContextSelectDestination.AKLGGNPMOHG. Its last return (the adjacency test) goes
    /// through ExtendJumpRange, which adds the officer's extra jumps.</summary>
    static void InjectCommanderJumpRangeHook(ModuleDefinition module, TypeDefinition helper)
    {
        var context = module.Types.Single(t => t.Name == "WarRoomInputContextSelectDestination");
        var extend = helper.Methods.Single(m => m.Name == "ExtendJumpRange");
        var checks = context.Methods.Where(m => m.HasBody && m.Parameters.Count == 2 &&
            m.Parameters[0].ParameterType.FullName == "System.Int32" && m.Parameters[1].ParameterType.Name == "AnchorPoint" &&
            m.Body.Instructions.Any(i => i.Operand is FieldReference f && f.Name == "To" &&
                f.DeclaringType.Name == "NavigationNode")).ToList();
        if (checks.Count == 0) throw new InvalidOperationException("could not find the War Room jump range check");
        foreach (var check in checks)
        {
            if (check.Body.Instructions.Any(i => i.Operand is MethodReference existing && existing.Name == extend.Name &&
                existing.DeclaringType.FullName == helper.FullName)) continue;
            var ret = check.Body.Instructions.Last();
            if (ret.OpCode != OpCodes.Ret || ret.Previous.OpCode != OpCodes.Ceq)
                throw new InvalidOperationException("unexpected jump range check IL in " + check.FullName);
            var il = check.Body.GetILProcessor();
            ret.OpCode = OpCodes.Ldarg_0;
            ret.Operand = null;
            var loadFrom = Instruction.Create(OpCodes.Ldarg_1);
            var loadTo = Instruction.Create(OpCodes.Ldarg_2);
            var call = Instruction.Create(OpCodes.Call, extend);
            il.InsertAfter(ret, loadFrom);
            il.InsertAfter(loadFrom, loadTo);
            il.InsertAfter(loadTo, call);
            il.InsertAfter(call, Instruction.Create(OpCodes.Ret));
            check.Body.MaxStackSize = Math.Max(check.Body.MaxStackSize, 4);
        }
        Console.WriteLine("Hooked officer jump range into the War Room destination check (" + checks.Count + ")");
    }

    static void InjectCommanderStatModifierHooks(ModuleDefinition module, TypeDefinition helper)
    {
        var posture = module.Types.Single(t => t.Name == "Posture");
        var ship = posture.Fields.Single(f => f.Name == "NLMPABLKJHE" && f.FieldType.Name == "ShipInfo");
        var mitigate = helper.Methods.Single(m => m.Name == "MitigatePosturePenalty");
        var longBranches = typeof(OpCodes).GetFields().Where(f => f.FieldType == typeof(OpCode))
            .Select(f => (OpCode)f.GetValue(null)).Where(op => op.OperandType == OperandType.InlineBrTarget)
            .ToDictionary(op => op.Name);
        foreach (var method in posture.Methods.Where(m => m.HasBody))
        {
            var sites = method.Body.Instructions.Where(i => i.Operand is MethodReference call &&
                call.Name == "ApplyCommand" && call.DeclaringType.Name == "SubSystemBase" &&
                !(i.Previous.Operand is MethodReference previous && previous.FullName == mitigate.FullName)).ToArray();
            if (sites.Length == 0) continue;
            var il = method.Body.GetILProcessor();
            foreach (var site in sites)
            {
                // Keep branches targeting ApplyCommand on the mitigation path.
                var applyCommand = Instruction.Create(site.OpCode, (MethodReference)site.Operand);
                site.OpCode = OpCodes.Ldarg_0;
                site.Operand = null;
                var loadShip = Instruction.Create(OpCodes.Ldfld, ship);
                var reduce = Instruction.Create(OpCodes.Call, mitigate);
                il.InsertAfter(site, loadShip);
                il.InsertAfter(loadShip, reduce);
                il.InsertAfter(reduce, applyCommand);
            }
            foreach (var branch in method.Body.Instructions.Where(i => i.OpCode.OperandType == OperandType.ShortInlineBrTarget))
                branch.OpCode = longBranches[branch.OpCode.Name.Substring(0, branch.OpCode.Name.Length - 2)];
        }
        InjectCommanderTyliumHook(module, helper);
        InjectCommanderJumpRangeHook(module, helper);
        var report = module.Types.Single(t => t.Name == "TyliumReportPanel");
        var includeIncome = helper.Methods.Single(m => m.Name == "IncludeQuorumIncome");
        var incomeFilters = report.Methods.Where(m => m.HasBody && m.Body.Instructions.Any(i =>
            i.Operand is FieldReference field && field.Name == "incomeTotalLabel" && i.OpCode == OpCodes.Ldfld))
            .SelectMany(m => m.Body.Instructions).Where(i =>
                i.OpCode == OpCodes.Ldfld && i.Operand is FieldReference field &&
                field.Name == "FDINMFBDPPG" && field.DeclaringType.Name == "LDANOEBJPPF" &&
                i.Next.OpCode.FlowControl == FlowControl.Cond_Branch).ToList();
        foreach (var filter in incomeFilters)
        {
            filter.OpCode = OpCodes.Call;
            filter.Operand = includeIncome;
        }

        var commander = module.Types.Single(t => t.Name == "FleetCommander");
        var fleetStrength = commander.Methods.Single(m => m.Name == "ApplyFleetGroupSpecialisation");
        var crossTraining = helper.Methods.Single(m => m.Name == "ApplyCrossTraining");
        var clearCrossTraining = helper.Methods.Single(m => m.Name == "ClearCrossTraining");
        if (!fleetStrength.Body.Instructions.Any(i => i.Operand is MethodReference call &&
            call.FullName == crossTraining.FullName))
        {
            var il = fleetStrength.Body.GetILProcessor();
            var first = fleetStrength.Body.Instructions[0];
            var clamp = fleetStrength.Body.Instructions.Single(i => i.Operand is MethodReference call &&
                call.Name == "Clamp" && call.DeclaringType.FullName == "UnityEngine.Mathf");
            var limit = clamp.Previous;
            il.InsertBefore(first, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, Instruction.Create(OpCodes.Call, clearCrossTraining));
            var finish = fleetStrength.Body.Instructions.Last();
            if (finish.OpCode != OpCodes.Ret) throw new InvalidOperationException("unexpected Fleet Strength return");
            finish.OpCode = OpCodes.Ldarg_0;
            var newLimit = Instruction.Create(OpCodes.Nop);
            newLimit.OpCode = limit.OpCode;
            newLimit.Operand = limit.Operand;
            il.Append(newLimit);
            il.Append(Instruction.Create(OpCodes.Call, crossTraining));
            il.Append(Instruction.Create(OpCodes.Ret));

            var removals = commander.Methods.Where(m => m.HasBody && m.Body.Instructions.Any(i =>
                i.Operand is MethodReference call && call.Name == "RemoveStrength" &&
                call.DeclaringType.Name == "SubSystemBase"));
            foreach (var removal in removals)
            {
                var removeIl = removal.Body.GetILProcessor();
                var start = removal.Body.Instructions[0];
                removeIl.InsertBefore(start, Instruction.Create(OpCodes.Ldarg_0));
                removeIl.InsertBefore(start, Instruction.Create(OpCodes.Call, clearCrossTraining));
            }
        }
        var apply = helper.Methods.Single(m => m.Name == "Apply" && m.Parameters.Count == 3);
        var methods = new[] {
            new { Name = "CalculateFlagshipPercentageBonus", Count = 2 },
            new { Name = "CalculateFlagshipFighterPercentageBonus", Count = 2 },
            new { Name = "CalculateFlagshipFixedBonus", Count = 3 },
            new { Name = "CalculateFleetFixedBonus", Count = 2 },
            new { Name = "LHDBHIDIKNA", Count = 2 }
        };
        foreach (var spec in methods)
        {
            var method = commander.Methods.Single(m => m.Name == spec.Name && m.Parameters.Count == spec.Count);
            if (method.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
                                                  mr.DeclaringType.FullName == helper.FullName && mr.Name == apply.Name))
                continue;
            var result = new VariableDefinition(module.TypeSystem.Single);
            method.Body.Variables.Add(result);
            method.Body.InitLocals = true;
            var il = method.Body.GetILProcessor();
            foreach (var ret in method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToArray())
            {
                // Re-purpose the return instruction itself so any existing branch to it
                // still flows through the modifier.
                ret.OpCode = OpCodes.Stloc;
                ret.Operand = result;
                Instruction cursor = ret;
                foreach (var instruction in new[] {
                    Instruction.Create(OpCodes.Ldarg_0),
                    Instruction.Create(OpCodes.Ldarg_1),
                    Instruction.Create(OpCodes.Ldloc, result),
                    Instruction.Create(OpCodes.Call, apply),
                    Instruction.Create(OpCodes.Ret)
                }) {
                    il.InsertAfter(cursor, instruction);
                    cursor = instruction;
                }
            }
            method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 3);
        }
        Console.WriteLine("Injected custom commander stat modifiers into native commander bonus calculations");
    }

    static void InjectModuleSubsystemHooks(ModuleDefinition module, TypeDefinition helper)
    {
        // Stock modules read one subsystem for their rate. Every call to that getter is wrapped so the ship's
        // CustomModuleSubsystems entries (if any) replace the result:
        //   RegenerativeHullResinModule: rate = Engineering.GetHullRepairRate(hullPerTick)
        //        -> CustomModuleSubsystems.HullResin(rate, this, this.hullPerTick)
        //   MunitionFactoryModule: rate = Armory.GetMunitionResupplyRate()
        //        -> CustomModuleSubsystems.MunitionFactory(rate, this)
        // Only real-name calls are wrapped; the obfuscator's decoy copies call other names and never run.
        var hullHook = helper.Methods.Single(m => m.Name == "HullResin" && m.Parameters.Count == 3);
        var munitionHook = helper.Methods.Single(m => m.Name == "MunitionFactory" && m.Parameters.Count == 2);
        int wrapped = 0;
        foreach (var target in new[] { "RegenerativeHullResinModule", "MunitionFactoryModule" })
        {
            var type = module.Types.Single(t => t.Name == target);
            bool resin = target == "RegenerativeHullResinModule";
            var hook = resin ? hullHook : munitionHook;
            var hullField = resin ? type.Fields.Single(f => f.Name == "hullPerTick") : null;
            foreach (var method in type.Methods.Where(m => m.HasBody))
            {
                var calls = method.Body.Instructions.Where(i => (i.OpCode == OpCodes.Call || i.OpCode == OpCodes.Callvirt) &&
                    i.Operand is MethodReference mr && (resin
                        ? mr.Name == "GetHullRepairRate" && mr.DeclaringType.Name == "Engineering"
                        : mr.Name == "GetMunitionResupplyRate" && mr.DeclaringType.Name == "Armory")).ToList();
                if (calls.Count == 0) continue;
                if (method.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference hr &&
                                                      hr.DeclaringType.FullName == helper.FullName && hr.Name == hook.Name))
                    continue;                                   // already wrapped (rebuilding an updated DLL)
                var il = method.Body.GetILProcessor();
                foreach (var call in calls)
                {
                    Instruction cursor = call;
                    var added = resin
                        ? new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_0),
                                  Instruction.Create(OpCodes.Ldfld, hullField), Instruction.Create(OpCodes.Call, hook) }
                        : new[] { Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Call, hook) };
                    foreach (var instruction in added) { il.InsertAfter(cursor, instruction); cursor = instruction; }
                    wrapped++;
                }
                method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 4);
            }
        }
        var statFields = new[] {
            new { Type = "Jammer", Member = "jamRange", Stat = "JammingRange", Integer = false },
            new { Type = "DeployPlatingModule", Member = "platingDeploymentRate", Stat = "DeployPlatingRate", Integer = false },
            new { Type = "DeployPlatingModule", Member = "deployRange", Stat = "DeployPlatingRange", Integer = false },
            new { Type = "MiniJumpAgent", Member = "jumpRangeHorizontal", Stat = "MiniJumpHorizontal", Integer = false },
            new { Type = "MiniJumpAgent", Member = "jumpRangeVertical", Stat = "MiniJumpVertical", Integer = false },
            new { Type = "StealthModule", Member = "get_StealthRechargeRate", Stat = "StealthRecharge", Integer = false },
            new { Type = "PredictiveAuguryModule", Member = "maxAmmunition", Stat = "AuguryUses", Integer = true },
            new { Type = "RelayOrderModule", Member = "jumpRounds", Stat = "RelayJumpDelay", Integer = true },
            new { Type = "TurnaroundRepairBayModule", Member = "fullRepairPercent", Stat = "TurnaroundFraction", Integer = false },
            new { Type = "CoordinatedReloadModule", Member = "munitionCooldownReduction", Stat = "CoordinatedReloadReduction", Integer = true },
            new { Type = "MachineLearningMatrixModule", Member = "evadePerHit", Stat = "LearningEvade", Integer = false },
            new { Type = "RSpamModule", Member = "range", Stat = "RSpamRange", Integer = false },
            new { Type = "ResupplyMunitionModule", Member = "deployRange", Stat = "TargetedResupplyRange", Integer = false },
            new { Type = "JuryRigBoosterModule", Member = "boostValue", Stat = "TechnicalBoost", Integer = false },
            new { Type = "ReinforcementModule", Member = "marinesPerRaptor", Stat = "MarineReinforcement", Integer = true }
        };
        var longBranches = typeof(OpCodes).GetFields().Where(f => f.FieldType == typeof(OpCode))
            .Select(f => (OpCode)f.GetValue(null)).Where(op => op.OperandType == OperandType.InlineBrTarget)
            .ToDictionary(op => op.Name);
        foreach (var entry in statFields)
        {
            var scale = helper.Methods.Single(m => m.Name == (entry.Integer ? "ScaleCount" : "Scale"));
            int stat = (int)helper.Fields.Single(f => f.Name == entry.Stat).Constant;
            var type = module.Types.Single(t => t.Name == entry.Type);
            foreach (var method in type.Methods.Where(m => m.HasBody && !m.IsStatic))
            {
                var reads = method.Body.Instructions.Where(i =>
                    (i.OpCode == OpCodes.Ldfld && i.Previous.OpCode == OpCodes.Ldarg_0 &&
                        i.Operand is FieldReference field && field.Name == entry.Member &&
                        field.DeclaringType.Name == entry.Type) ||
                    (entry.Stat == "StealthRecharge" && i.Operand is MethodReference call &&
                        (call.Name == entry.Member && call.DeclaringType.Name == "TechLab" ||
                         call.Name == "Recharge" && call.DeclaringType.Name == "CustomStealthFallback"))).ToArray();
                if (reads.Length == 0) continue;
                var il = method.Body.GetILProcessor();
                foreach (var read in reads)
                {
                    if (read.Next?.Next?.Next?.Operand is MethodReference call && call.FullName == scale.FullName)
                        continue;
                    var owner = Instruction.Create(OpCodes.Ldarg_0);
                    var code = Instruction.Create(OpCodes.Ldc_I4, stat);
                    il.InsertAfter(read, owner);
                    il.InsertAfter(owner, code);
                    il.InsertAfter(code, Instruction.Create(OpCodes.Call, scale));
                    wrapped++;
                }
                foreach (var branch in method.Body.Instructions.Where(i => i.OpCode.OperandType == OperandType.ShortInlineBrTarget))
                    branch.OpCode = longBranches[branch.OpCode.Name.Substring(0, branch.OpCode.Name.Length - 2)];
            }
        }
        Console.WriteLine("Injected module subsystem drivers into native ability stats (" + wrapped + " call(s))");
    }

    static void InjectSubsystemModifierHooks(ModuleDefinition module, TypeDefinition helper)
    {
        // ShipDataTable.GetCrewVeterancyBonus(ship, stat, battle) is the funnel for every
        // crew-veterancy consumer (percentage, fixed and the SubSystemBase tooltip helper).
        // Each return becomes: result -> CustomSubsystemModifiers.Apply(ship, stat, result).
        var table = module.Types.Single(t => t.Name == "ShipDataTable");
        var apply = helper.Methods.Single(m => m.Name == "Apply" && m.Parameters.Count == 3);
        var method = table.Methods.Single(m => m.Name == "GetCrewVeterancyBonus" && m.Parameters.Count == 3 &&
            m.Parameters[0].ParameterType.Name == "ShipInfo" && m.Parameters[1].ParameterType.Name == "FEDNAJLFKEF" &&
            m.ReturnType.FullName == "System.Single");
        if (method.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
                                              mr.DeclaringType.FullName == helper.FullName && mr.Name == apply.Name))
            return;
        var result = new VariableDefinition(module.TypeSystem.Single);
        method.Body.Variables.Add(result);
        method.Body.InitLocals = true;
        var il = method.Body.GetILProcessor();
        var returns = method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToArray();
        if (returns.Length == 0) throw new InvalidOperationException("GetCrewVeterancyBonus has no return site");
        foreach (var ret in returns)
        {
            // Re-purpose the return itself so branches aimed at it still pass the hook.
            ret.OpCode = OpCodes.Stloc;
            ret.Operand = result;
            Instruction cursor = ret;
            foreach (var instruction in new[] {
                Instruction.Create(OpCodes.Ldarg_1),
                Instruction.Create(OpCodes.Ldarg_2),
                Instruction.Create(OpCodes.Ldloc, result),
                Instruction.Create(OpCodes.Call, apply),
                Instruction.Create(OpCodes.Ret)
            }) {
                il.InsertAfter(cursor, instruction);
                cursor = instruction;
            }
        }
        method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 3);
        Console.WriteLine("Injected subsystem crew modifiers into ShipDataTable.GetCrewVeterancyBonus (" + returns.Length + " returns)");
    }

    static void ReplaceCommanderRankLookup(TypeDefinition tree, TypeDefinition helper, FieldDefinition ranks,
                                           MethodReference getRank, MethodDefinition method, int abilityLocal,
                                           int indexLocal, bool readAbilityFromChoiceArray)
    {
        if (method.Body.Instructions.Any(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr &&
            mr.DeclaringType.FullName == helper.FullName && mr.Name == getRank.Name)) return;

        var fields = method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ldsfld && i.Operand is FieldReference fr &&
            fr.Name == ranks.Name && fr.DeclaringType.FullName == tree.FullName).ToList();
        if (fields.Count != 1) throw new InvalidOperationException("unexpected number of ability level lookups in " + method.FullName);
        var fieldLoad = fields[0]; var indexLoad = fieldLoad.Next; var arrayRead = indexLoad == null ? null : indexLoad.Next;
        if (indexLoad == null || arrayRead == null || arrayRead.OpCode != OpCodes.Ldelem_I4)
            throw new InvalidOperationException("unexpected ability level lookup IL in " + method.FullName);
        var il = method.Body.GetILProcessor();
        var insert = new List<Instruction>();
        if (readAbilityFromChoiceArray)
        {
            // DKAFHNBPEMM locals 5 and 10 hold the choices array and its current index.
            insert.Add(Instruction.Create(OpCodes.Ldloc, method.Body.Variables[5]));
            insert.Add(Instruction.Create(OpCodes.Ldloc, method.Body.Variables[10]));
            insert.Add(Instruction.Create(OpCodes.Ldelem_I4));
            insert.Add(Instruction.Create(OpCodes.Ldloc, method.Body.Variables[10]));
        }
        else
        {
            insert.Add(Instruction.Create(OpCodes.Ldloc, method.Body.Variables[abilityLocal]));
            insert.Add(Instruction.Create(OpCodes.Ldloc, method.Body.Variables[indexLocal]));
        }
        insert.Add(Instruction.Create(OpCodes.Ldsfld, ranks));
        insert.Add(Instruction.Create(OpCodes.Call, getRank));
        foreach (var instruction in insert) il.InsertBefore(fieldLoad, instruction);
        fieldLoad.OpCode = OpCodes.Nop; fieldLoad.Operand = null;
        indexLoad.OpCode = OpCodes.Nop; indexLoad.Operand = null;
        arrayRead.OpCode = OpCodes.Nop; arrayRead.Operand = null;
        method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 4);
    }

    static void FixCommanderNodeLoop(MethodDefinition method)
    {
        var instructions = method.Body.Instructions;
        var choices = instructions.Single(i => i.OpCode == OpCodes.Ldfld &&
            i.Operand is FieldReference field && field.Name == "Specialisations" &&
            field.DeclaringType.Name == "CommanderSpecialisationBySubSystem");
        var enter = choices.Next.Next.Next.Next;
        var firstNode = enter.Next;
        // The loop's back edge is the method's last blt. Do not count from the end:
        // WrapCommanderReturns adds a call before the ret.
        var repeat = instructions.Last(i => i.OpCode == OpCodes.Blt_S || i.OpCode == OpCodes.Blt);
        var condition = repeat.Previous.Previous.Previous.Previous;
        if ((enter.OpCode != OpCodes.Br_S && enter.OpCode != OpCodes.Br) ||
            firstNode.OpCode != OpCodes.Newobj ||
            (repeat.OpCode != OpCodes.Blt_S && repeat.OpCode != OpCodes.Blt) ||
            repeat.Previous.OpCode != OpCodes.Conv_I4 ||
            repeat.Previous.Previous.OpCode != OpCodes.Ldlen)
            throw new InvalidOperationException("unexpected commander node loop IL in " + method.FullName);

        // The longer rank lookup can exceed an 8-bit branch in either direction.
        // Rebuild both targets from the loop structure to repair existing DLLs too.
        enter.OpCode = OpCodes.Br;
        enter.Operand = condition;
        repeat.OpCode = OpCodes.Blt;
        repeat.Operand = firstNode;
    }

    /// <summary>Passes every return value of a static (CommanderData, DataTables) method through
    /// helper(value, commander). Safe to run again on an already wrapped method.</summary>
    static void WrapCommanderReturns(MethodDefinition method, MethodDefinition wrapper)
    {
        if (method.Body.Instructions.Any(i => i.Operand is MethodReference call && call.FullName == wrapper.FullName))
            return;
        if (method.Parameters.Count < 1 || method.Parameters[0].ParameterType.Name != "CommanderData")
            throw new InvalidOperationException("unexpected commander method signature: " + method.FullName);
        var il = method.Body.GetILProcessor();
        foreach (var ret in method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToList())
        {
            // Reuse the ret as the first new instruction so branches to it still land here.
            ret.OpCode = OpCodes.Ldarg_0;
            ret.Operand = null;
            var call = Instruction.Create(OpCodes.Call, wrapper);
            il.InsertAfter(ret, call);
            il.InsertAfter(call, Instruction.Create(OpCodes.Ret));
        }
        method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 2) + 1;
    }

    static void SetComponentBoostLimit(Instruction instruction, int limit, OpCode original)
    {
        if (instruction.OpCode != original &&
            (instruction.OpCode != OpCodes.Ldc_I4_S || (sbyte)instruction.Operand != limit))
            throw new InvalidOperationException("unexpected ship component boost limit");
        instruction.OpCode = OpCodes.Ldc_I4_S;
        instruction.Operand = (sbyte)limit;
    }

    static void ExpandComponentBoost(ModuleDefinition module, TypeDefinition helper,
        TypeDefinition tree, MethodDefinition nodes)
    {
        int limit = (int)helper.Fields.Single(f => f.Name == "ComponentBoostLevels").Constant;
        var rankLoad = nodes.Body.Instructions.Single(i => i.OpCode == OpCodes.Ldfld &&
            i.Operand is FieldReference field && field.Name == "FleetSpecialisationRank");
        var loopEnd = nodes.Body.Instructions.Single(i => i.OpCode == OpCodes.Ble_S &&
            i.Offset > rankLoad.Offset);
        SetComponentBoostLimit(loopEnd.Previous, limit, OpCodes.Ldc_I4_5);

        var offers = tree.Methods.Single(m => m.Name == "NJDJOFENMNG" && m.Parameters.Count == 2);
        var offerLimit = offers.Body.Instructions.First(i => i.OpCode == OpCodes.Bgt_S).Previous;
        SetComponentBoostLimit(offerLimit, limit, OpCodes.Ldc_I4_5);

        var commander = module.Types.Single(t => t.Name == "FleetCommander");
        var apply = commander.Methods.Single(m => m.Name == "ApplyFleetGroupSpecialisation");
        var clamp = apply.Body.Instructions.Single(i => i.OpCode == OpCodes.Call &&
            i.Operand is MethodReference call && call.Name == "Clamp" &&
            call.DeclaringType.FullName == "UnityEngine.Mathf");
        SetComponentBoostLimit(clamp.Previous, limit, OpCodes.Ldc_I4_5);
        var crossTraining = apply.Body.Instructions.SingleOrDefault(i => i.Operand is MethodReference call &&
            call.Name == "ApplyCrossTraining" && call.DeclaringType.Name == "CustomCommanderStatModifiers");
        if (crossTraining != null)
            SetComponentBoostLimit(crossTraining.Previous, limit, OpCodes.Ldc_I4_5);
    }

    static void InjectCommanderAbilityLevelHooks(ModuleDefinition module, TypeDefinition helper)
    {
        var tree = module.Types.Single(t => t.Name == "OPHEFGLELFC");
        var migration = module.Types.Single(t => t.Name == "CampaignManager").Methods.Single(m =>
            m.Name == "CLCLBJDPLDP" && m.Parameters.Count == 1 &&
            m.Parameters[0].ParameterType.Name == "CommanderData");
        var keepsCharismatic = helper.Methods.Single(m => m.Name == "CicOffersCharismatic");
        if (!migration.Body.Instructions.Any(i => i.Operand is MethodReference call &&
            call.FullName == keepsCharismatic.FullName))
        {
            var first = migration.Body.Instructions[0];
            var migrationIl = migration.Body.GetILProcessor();
            migrationIl.InsertBefore(first, Instruction.Create(OpCodes.Call, keepsCharismatic));
            migrationIl.InsertBefore(first, Instruction.Create(OpCodes.Brfalse, first));
            migrationIl.InsertBefore(first, Instruction.Create(OpCodes.Ret));
        }
        var ranks = tree.Fields.Single(f => f.Name == "DCJDOFBHDJA");
        var getRank = helper.Methods.Single(m => m.Name == "GetUnlockRank" && m.Parameters.Count == 3);
        var offers = tree.Methods.Single(m => m.Name == "JABBOLKFKOL" && m.Parameters.Count == 2);
        ReplaceCommanderRankLookup(tree, helper, ranks, getRank, offers, 4, 3, false);
        var nodes = tree.Methods.Single(m => m.Name == "DKAFHNBPEMM" && m.Parameters.Count == 2);
        FixCommanderNodeLoop(nodes);
        ExpandComponentBoost(module, helper, tree, nodes);
        ReplaceCommanderRankLookup(tree, helper, ranks, getRank, nodes, 0, 0, true);
        // Skill-tree rules: prerequisites, exclusions, branch depth and free Captain choice.
        WrapCommanderReturns(offers, helper.Methods.Single(m => m.Name == "FilterOffers"));
        WrapCommanderReturns(nodes, helper.Methods.Single(m => m.Name == "ApplyTreeStates"));
        var widget = module.Types.Single(t => t.Name == "SkillSelectWidget");
        var findSkill = helper.Methods.Single(m => m.Name == "FindCaptainSkill");
        var lookups = widget.Methods.Where(m => m.HasBody).SelectMany(m => m.Body.Instructions)
            .Where(i => (i.OpCode == OpCodes.Ldelem_Any &&
                i.Operand is TypeReference type && type.FullName == "CaptainSkill") ||
                (i.OpCode == OpCodes.Call && i.Operand is MethodReference call &&
                call.DeclaringType.FullName == helper.FullName && call.Name == findSkill.Name)).ToList();
        if (lookups.Count == 0) throw new InvalidOperationException("could not find the captain skill widget lookup");
        foreach (var lookup in lookups)
        {
            lookup.OpCode = OpCodes.Call;
            lookup.Operand = findSkill;
        }
        var commandDisplay = helper.Methods.Single(m => m.Name == "GetCommandSkillDisplay");
        var commandLookups = widget.Methods.Where(m => m.HasBody).SelectMany(m => m.Body.Instructions)
            .Where(i => (i.OpCode == OpCodes.Ldelem_Any && i.Operand is TypeReference type &&
                type.FullName == "CommandSkill") || (i.Operand is MethodReference call &&
                call.FullName == commandDisplay.FullName)).ToList();
        if (commandLookups.Count == 0) throw new InvalidOperationException("could not find the command skill widget lookup");
        foreach (var lookup in commandLookups)
        {
            lookup.OpCode = OpCodes.Call;
            lookup.Operand = commandDisplay;
        }
        var deployment = module.Types.Single(t => t.Name == "FleetGroupCommanderWidget");
        var setDeploymentTitle = helper.Methods.Single(m => m.Name == "SetDeploymentCommanderTitle");
        var deploymentTitles = deployment.Methods.Where(m => m.HasBody).SelectMany(m => m.Body.Instructions)
            .Where(i => i.Operand is MethodReference call &&
                ((call.DeclaringType.FullName == "UnityEngine.UI.Text" && call.Name == "set_text" &&
                  i.Previous.Operand is MethodReference formatter && formatter.Name == "JNEADLIDBOO" &&
                  formatter.DeclaringType.Name == "OPHEFGLELFC") || call.FullName == setDeploymentTitle.FullName))
            .ToArray();
        if (deploymentTitles.Length == 0)
            throw new InvalidOperationException("could not find the deployment commander title");
        foreach (var title in deploymentTitles)
        {
            title.OpCode = OpCodes.Call;
            title.Operand = setDeploymentTitle;
        }

        var panel = module.Types.Single(t => t.Name == "CommanderInfoPanel");
        var awake = panel.Methods.Single(m => m.Name == "Awake" && m.Parameters.Count == 0);
        var scroll = helper.Methods.Single(m => m.Name == "ConfigureSkillsScroll");
        if (!awake.Body.Instructions.Any(i => i.OpCode == OpCodes.Call &&
            i.Operand is MethodReference reference && reference.FullName == scroll.FullName))
        {
            var list = panel.Fields.Single(f => f.Name == "specialisationWidgetList");
            var ret = awake.Body.Instructions.Single(i => i.OpCode == OpCodes.Ret);
            var il = awake.Body.GetILProcessor();
            il.InsertBefore(ret, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(ret, Instruction.Create(OpCodes.Ldfld, list));
            il.InsertBefore(ret, Instruction.Create(OpCodes.Call, scroll));
        }
        var promotion = module.Types.Single(t => t.Name == "PromotionSelectWidget");
        var treeRow = helper.Methods.Single(m => m.Name == "GetTreeRow");
        var placement = promotion.Methods.Single(m => m.Name == "PJOOHKHGGFA" &&
            m.Parameters.Count == 2 && m.Body.Instructions.Any(i => i.Operand is FieldReference f &&
                f.Name == "captainSkillWidgetList"));
        var captainList = placement.Body.Instructions.Single(i => i.Operand is FieldReference f &&
            f.Name == "captainSkillWidgetList");
        var rowLookup = captainList.Next.Next.Next.Next;
        if (!(rowLookup.Operand is MethodReference rowMethod) ||
            (rowMethod.Name != "IOFKMKOBDJO" && rowMethod.Name != "GetTreeRow"))
            throw new InvalidOperationException("could not find the captain skill display row");
        rowLookup.OpCode = OpCodes.Call;
        rowLookup.Operand = treeRow;

        var orderRows = helper.Methods.Single(m => m.Name == "OrderTreeRows");
        foreach (var render in promotion.Methods.Where(m => m.HasBody))
        {
            var nodesCall = render.Body.Instructions.FirstOrDefault(i => i.Operand is MethodReference m &&
                m.DeclaringType == tree && m.Name == nodes.Name);
            if (nodesCall == null || nodesCall.Next.Operand is MethodReference ordered && ordered.Name == orderRows.Name)
                continue;
            render.Body.GetILProcessor().InsertAfter(nodesCall, Instruction.Create(OpCodes.Call, orderRows));
        }
        var configure = promotion.Methods.Single(m => m.Name == "Configure" && m.Parameters.Count == 2);
        var clearRespec = helper.Methods.Single(m => m.Name == "ClearRespecForTree");
        if (!configure.Body.Instructions.Any(i => i.Operand is MethodReference call &&
            call.FullName == clearRespec.FullName))
        {
            var first = configure.Body.Instructions[0];
            var il = configure.Body.GetILProcessor();
            il.InsertBefore(first, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, Instruction.Create(OpCodes.Call, clearRespec));
        }
        var placeRespec = helper.Methods.Single(m => m.Name == "PlaceRespecButton");
        var placementCall = configure.Body.Instructions.SingleOrDefault(i =>
            i.Operand is MethodReference call && call.FullName == placeRespec.FullName);
        if (placementCall == null || placementCall.Next.OpCode != OpCodes.Ret)
        {
            if (placementCall != null)
            {
                // Remove the previous entry hook when rebuilding a staged DLL.
                var load = placementCall.Previous.Previous.Previous;
                for (int i = 0; i < 4; i++, load = load.Next)
                {
                    load.OpCode = OpCodes.Nop;
                    load.Operand = null;
                }
            }
            var ret = configure.Body.Instructions.Single(i => i.OpCode == OpCodes.Ret);
            var il = configure.Body.GetILProcessor();
            ret.OpCode = OpCodes.Ldarg_0;
            var loadOfficer = Instruction.Create(OpCodes.Ldarg_1);
            var loadPromote = Instruction.Create(OpCodes.Ldarg_2);
            var callPlacement = Instruction.Create(OpCodes.Call, placeRespec);
            il.InsertAfter(ret, loadOfficer);
            il.InsertAfter(loadOfficer, loadPromote);
            il.InsertAfter(loadPromote, callPlacement);
            il.InsertAfter(callPlacement, Instruction.Create(OpCodes.Ret));
        }
        var promotionAwake = promotion.Methods.Single(m => m.Name == "Awake" && m.Parameters.Count == 0);
        var promotionScroll = helper.Methods.Single(m => m.Name == "ConfigurePromotionScroll");
        if (!promotionAwake.Body.Instructions.Any(i => i.OpCode == OpCodes.Call &&
            i.Operand is MethodReference reference && reference.FullName == promotionScroll.FullName))
        {
            var ret = promotionAwake.Body.Instructions.Single(i => i.OpCode == OpCodes.Ret);
            var il = promotionAwake.Body.GetILProcessor();
            il.InsertBefore(ret, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(ret, Instruction.Create(OpCodes.Call, promotionScroll));
        }
        var academy = module.Types.Single(t => t.Name == "FleetGroupAcademyPanel");
        var academyAwake = academy.Methods.Single(m => m.Name == "Awake" && m.Parameters.Count == 0);
        var rosterScroll = helper.Methods.Single(m => m.Name == "ConfigureRosterScroll");
        if (!academyAwake.Body.Instructions.Any(i => i.OpCode == OpCodes.Call &&
            i.Operand is MethodReference reference && reference.FullName == rosterScroll.FullName))
        {
            var ret = academyAwake.Body.Instructions.Single(i => i.OpCode == OpCodes.Ret);
            var il = academyAwake.Body.GetILProcessor();
            il.InsertBefore(ret, Instruction.Create(OpCodes.Ldarg_0));
            il.InsertBefore(ret, Instruction.Create(OpCodes.Call, rosterScroll));
        }
        Console.WriteLine("Replaced fixed three-choice commander level lookups with per-ability unlock ranks");
    }

    static void InjectStealthFallbackHooks(ModuleDefinition module, TypeDefinition helper)
    {
        // StealthModule and StealthBatteryWidget call TechLab rate getters (and SubSystemBase.IsOffline on their
        // TechLab field) with no null check, so stealth throws on ships without a Tech Bay (fighter squadrons).
        // Each call becomes a static CustomStealthFallback call taking the same TechLab: stack-compatible, stock
        // behaviour with a TechLab, Orion full-health rates without one. Decoy copies (CMGEDHHPHFB, AIACKIPACHL:
        // the recharge range under another name) are redirected too.
        var drain = helper.Methods.Single(m => m.Name == "Drain");
        var recharge = helper.Methods.Single(m => m.Name == "Recharge");
        var offline = helper.Methods.Single(m => m.Name == "IsOffline");
        int wrapped = 0;
        foreach (var target in new[] { "StealthModule", "StealthBatteryWidget" })
        {
            var type = module.Types.SingleOrDefault(t => t.Name == target);
            if (type == null) continue;
            foreach (var method in type.Methods.Where(m => m.HasBody))
            {
                foreach (var ins in method.Body.Instructions.ToList())
                {
                    if ((ins.OpCode != OpCodes.Call && ins.OpCode != OpCodes.Callvirt) || !(ins.Operand is MethodReference mr)) continue;
                    MethodDefinition hook = null;
                    if (mr.DeclaringType.Name == "TechLab" && mr.Parameters.Count == 0 && mr.ReturnType.FullName == "System.Single")
                    {
                        if (mr.Name == "get_StealthDrainRate") hook = drain;
                        else if (mr.Name == "get_StealthRechargeRate" || mr.Name == "CMGEDHHPHFB" || mr.Name == "AIACKIPACHL") hook = recharge;
                    }
                    else if (mr.Name == "get_IsOffline" && mr.DeclaringType.Name == "SubSystemBase" && ins.Previous != null &&
                             ins.Previous.OpCode == OpCodes.Ldfld && ins.Previous.Operand is FieldReference fr &&
                             fr.FieldType.Name == "TechLab")
                        hook = offline;
                    if (hook == null) continue;
                    ins.OpCode = OpCodes.Call;
                    ins.Operand = hook;
                    wrapped++;
                }
            }
        }
        Console.WriteLine("Injected stealth fallbacks for ships without a Tech Bay (" + wrapped + " call(s))");
    }

    static void InjectJammingHooks(ModuleDefinition module, TypeDefinition helper)
    {
        // Per-jammer jamming effects (dll_modules/CustomJamming.cs). Jammer's set_IsJammed(value) calls become
        // CustomJamming.SetJammed(target, value, this); in every method that checks IsJammed and reads a
        // JammingPenaltyInfo field, the check becomes CustomJamming.IsJammed(ship) and each field read
        // (ldfld on the struct's address) becomes CustomJamming.MaxVelocity / Evade / Accuracy(ref info).
        // Methods that read the penalties without an IsJammed check (the ship-info tooltip) are left alone.
        var setJammed = helper.Methods.Single(m => m.Name == "SetJammed");
        var isJammed = helper.Methods.Single(m => m.Name == "IsJammed");
        var readers = new Dictionary<string, MethodDefinition> {
            { "MaxVelocityPenalty", helper.Methods.Single(m => m.Name == "MaxVelocity") },
            { "EvadePenalty", helper.Methods.Single(m => m.Name == "Evade") },
            { "AccuracyPenalty", helper.Methods.Single(m => m.Name == "Accuracy") } };
        int sets = 0, checks = 0, reads = 0;
        var jammer = module.Types.Single(t => t.Name == "Jammer");
        foreach (var method in jammer.Methods.Where(m => m.HasBody && !m.IsStatic))
        {
            var il = method.Body.GetILProcessor();
            foreach (var ins in method.Body.Instructions.ToList())
            {
                if ((ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt) && ins.Operand is MethodReference mr &&
                    mr.Name == "set_IsJammed" && mr.DeclaringType.Name == "DestructableAssetInfo")
                {
                    il.InsertBefore(ins, Instruction.Create(OpCodes.Ldarg_0));
                    ins.OpCode = OpCodes.Call; ins.Operand = setJammed; sets++;
                }
            }
            method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 4);
        }
        foreach (var type in module.Types.SelectMany(t => new[] { t }.Concat(t.NestedTypes)))
        {
            if (type.FullName == helper.FullName) continue;
            foreach (var method in type.Methods.Where(m => m.HasBody))
            {
                var body = method.Body.Instructions;
                bool readsPenalty = body.Any(i => i.OpCode == OpCodes.Ldfld && i.Operand is FieldReference f &&
                                                  f.DeclaringType.Name == "JammingPenaltyInfo");
                bool checksJammed = body.Any(i => (i.OpCode == OpCodes.Call || i.OpCode == OpCodes.Callvirt) &&
                                                  i.Operand is MethodReference m && m.Name == "get_IsJammed" &&
                                                  m.DeclaringType.Name == "DestructableAssetInfo");
                if (!readsPenalty || !checksJammed) continue;
                foreach (var ins in body.ToList())
                {
                    if ((ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt) && ins.Operand is MethodReference m &&
                        m.Name == "get_IsJammed" && m.DeclaringType.Name == "DestructableAssetInfo")
                    { ins.OpCode = OpCodes.Call; ins.Operand = isJammed; checks++; }
                    else if (ins.OpCode == OpCodes.Ldfld && ins.Operand is FieldReference f &&
                             f.DeclaringType.Name == "JammingPenaltyInfo" && readers.ContainsKey(f.Name))
                    { ins.OpCode = OpCodes.Call; ins.Operand = readers[f.Name]; reads++; }
                }
            }
        }
        Console.WriteLine("Injected per-jammer jamming effects (" + sets + " jam flag(s), " + checks + " check(s), " + reads + " penalty read(s))");

        // Capital-ship jamming: BattleSimulation's Jam / JamCancel command handlers only act on ships whose prefab sets
        // ShipInfo.IsProxy (squadrons), so a capital ship's Jam order was accepted but never set Jammer.JamActive and
        // its Jamming button read "off" again the next turn. In every method that reads IsProxy and then calls
        // Jammer.set_JamActive, the IsProxy read becomes CustomJamming.CanCommandJam(ship) (IsProxy or has a Jammer).
        var canJam = helper.Methods.Single(m => m.Name == "CanCommandJam");
        int gates = 0;
        foreach (var type in module.Types.SelectMany(t => new[] { t }.Concat(t.NestedTypes)))
        {
            if (type.FullName == helper.FullName) continue;
            foreach (var method in type.Methods.Where(m => m.HasBody))
            {
                var body = method.Body.Instructions;
                bool setsActive = body.Any(i => (i.OpCode == OpCodes.Call || i.OpCode == OpCodes.Callvirt) &&
                                                i.Operand is MethodReference m && m.Name == "set_JamActive" &&
                                                m.DeclaringType.Name == "Jammer");
                if (!setsActive) continue;
                foreach (var ins in body)
                    if (ins.OpCode == OpCodes.Ldfld && ins.Operand is FieldReference f && f.Name == "IsProxy" &&
                        f.DeclaringType.Name == "ShipInfo")
                    { ins.OpCode = OpCodes.Call; ins.Operand = canJam; gates++; }
            }
        }
        Console.WriteLine("Let capital ships with a Jammer take jam orders (" + gates + " check(s))");

        var tickBattery = helper.Methods.Single(m => m.Name == "TickBattery");
        var allowActivation = helper.Methods.Single(m => m.Name == "AllowActivation");
        var pauseRecharge = helper.Methods.Single(m => m.Name == "PauseStealthRecharge");
        var jammerType = module.Types.Single(t => t.Name == "Jammer");
        var tick = jammerType.Methods.Single(m => m.Name == "Tick" && !m.HasParameters);
        var setActive = jammerType.Methods.Single(m => m.Name == "set_JamActive");
        var recharge = module.Types.Single(t => t.Name == "StealthModule").Methods.Single(m => m.Name == "MDGAAEOJBBE");
        if (tick.Body.Instructions.Any(i => i.Operand is MethodReference m && m.FullName == tickBattery.FullName))
            return;

        var tickIl = tick.Body.GetILProcessor();
        var tickStart = tick.Body.Instructions[0];
        tickIl.InsertBefore(tickStart, Instruction.Create(OpCodes.Ldarg_0));
        tickIl.InsertBefore(tickStart, Instruction.Create(OpCodes.Call, tickBattery));

        var activationIl = setActive.Body.GetILProcessor();
        var activationStart = setActive.Body.Instructions[0];
        activationIl.InsertBefore(activationStart, Instruction.Create(OpCodes.Ldarg_0));
        activationIl.InsertBefore(activationStart, Instruction.Create(OpCodes.Ldarg_1));
        activationIl.InsertBefore(activationStart, Instruction.Create(OpCodes.Call, allowActivation));
        activationIl.InsertBefore(activationStart, Instruction.Create(OpCodes.Starg, setActive.Parameters[0]));

        var rechargeIl = recharge.Body.GetILProcessor();
        var rechargeStart = recharge.Body.Instructions[0];
        rechargeIl.InsertBefore(rechargeStart, Instruction.Create(OpCodes.Ldarg_0));
        rechargeIl.InsertBefore(rechargeStart, Instruction.Create(OpCodes.Call, pauseRecharge));
        rechargeIl.InsertBefore(rechargeStart, Instruction.Create(OpCodes.Brfalse, rechargeStart));
        rechargeIl.InsertBefore(rechargeStart, Instruction.Create(OpCodes.Ret));
        Console.WriteLine("Injected capital jammer battery drain, activation check and shared battery recharge guard");
    }

    static void InjectCampaignRefit(ModuleDefinition module, TypeDefinition helper)
    {
        var widget = module.Types.Single(t => t.Name == "ShipInfoWidget");
        var awake = widget.Methods.Single(m => m.Name == "Awake");
        var button = widget.Fields.Single(f => f.Name == "editNameButton");
        var attach = helper.Methods.Single(m => m.Name == "Attach");
        var il = awake.Body.GetILProcessor();
        var start = awake.Body.Instructions[0];
        il.InsertBefore(start, Instruction.Create(OpCodes.Ldarg_0));
        il.InsertBefore(start, Instruction.Create(OpCodes.Ldarg_0));
        il.InsertBefore(start, Instruction.Create(OpCodes.Ldfld, button));
        il.InsertBefore(start, Instruction.Create(OpCodes.Call, attach));
    }

    static void InjectTimedCampaignRefit(ModuleDefinition module, TypeDefinition helper)
    {
        var queue = module.Types.Single(t => t.Name == "BuildShipQueueItem");
        if (queue.Fields.Any(f => f.Name == "DeadlockRefitShip")) return;
        var ship = module.Types.Single(t => t.Name == "FleetShip");
        queue.Fields.Add(new FieldDefinition("DeadlockRefitShip", FieldAttributes.Public, ship));

        var tick = module.Types.Single(t => t.Name == "WarRoomManager").Methods
            .Single(m => m.Name == "BLJECKLGLHK");
        var create = tick.Body.Instructions.Single(i => i.Operand is MethodReference m &&
            m.DeclaringType.Name == "LIGEOBJBCGI" && m.Name == "AAAHADENEAN");
        var destinationStore = tick.Body.Instructions.Single(i => i.OpCode == OpCodes.Stloc_S &&
            ((VariableDefinition)i.Operand).VariableType.Name == "FleetGroup");
        var start = destinationStore.Next;
        var addCompletedFleet = create.Next.Next;
        var complete = helper.Methods.Single(m => m.Name == "CompleteQueuedRefit");
        var tickIl = tick.Body.GetILProcessor();
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldloc, tick.Body.Variables.Single(v => v.VariableType.Name == "BuildShipQueueItem" && v.Index == 11)),
            Instruction.Create(OpCodes.Ldloc, (VariableDefinition)destinationStore.Operand),
            Instruction.Create(OpCodes.Call, complete),
            Instruction.Create(OpCodes.Brtrue, addCompletedFleet)
        })
            tickIl.InsertBefore(start, instruction);

        var rush = module.Types.Single(t => t.Name == "BuildShipsPanel").Methods
            .Single(m => m.Name == "MBIKADBHKNF");
        var rushIl = rush.Body.GetILProcessor();
        var rushStart = rush.Body.Instructions[0];
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldarg, rush.Parameters[3]),
            Instruction.Create(OpCodes.Call, helper.Methods.Single(m => m.Name == "IsQueuedRefit")),
            Instruction.Create(OpCodes.Brfalse, rushStart),
            Instruction.Create(OpCodes.Ldc_I4_0),
            Instruction.Create(OpCodes.Ret)
        })
            rushIl.InsertBefore(rushStart, instruction);
    }

    static void AllowDroneSelfTarget(ModuleDefinition module, string targetMethod)
    {
        var battle = module.Types.Single(t => t.Name == "BattleManager");
        var targets = battle.Methods.Single(m => m.Name == targetMethod);
        var predicate = ((MethodReference)targets.Body.Instructions.First(i => i.OpCode == OpCodes.Ldftn).Operand).Resolve();
        var filterCall = predicate.Body.Instructions.Single(i =>
            i.Operand is MethodReference m && m.Name == "MEFGJONDLMN");
        var rejected = (Instruction)filterCall.Next.Operand;
        var platingChecks = filterCall.Next.Next;
        var stockFilter = ((MethodReference)filterCall.Operand).Resolve();
        var shipChecks = stockFilter.Body.Instructions.Select(i => i.Operand).OfType<MethodReference>()
            .Single(m => m.Name == "MCLMJCIALMA");
        var first = predicate.Body.Instructions[0];
        var moduleField = (FieldReference)first.Next.Operand;
        var shipGetter = (MethodReference)first.Next.Next.Operand;
        var il = predicate.Body.GetILProcessor();
        var enabled = module.Types.Single(t => t.Name == "CustomCampaignRefit")
            .Methods.Single(m => m.Name == "DroneSelfTargeting");
        il.InsertBefore(first, Instruction.Create(OpCodes.Call, enabled));
        il.InsertBefore(first, Instruction.Create(OpCodes.Brfalse, first));
        // Self-targeting uses the stock ship checks with allowSelf=true, then the same plating-specific checks as allies.
        foreach (var instruction in new[] {
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, moduleField),
            Instruction.Create(OpCodes.Callvirt, shipGetter),
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Bne_Un, first),
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Ldarg_1),
            Instruction.Create(OpCodes.Ldc_I4_0),
            Instruction.Create(OpCodes.Ldc_I4_1),
            Instruction.Create(OpCodes.Call, shipChecks),
            Instruction.Create(OpCodes.Brfalse, rejected),
            Instruction.Create(OpCodes.Br, platingChecks)
        }) il.InsertBefore(first, instruction);
        predicate.Body.MaxStackSize = Math.Max(predicate.Body.MaxStackSize, 4);
        Console.WriteLine("Enabled eligible casters in " + targetMethod);
    }

    static void InjectMissileScreen(ModuleDefinition module, TypeDefinition screen)
    {
        var missile = module.Types.Single(t => t.Name == "Missile");
        var projectile = module.Types.Single(t => t.Name == "KFILMGGOJGD");
        var tick = missile.Methods.Single(m => m.Name == "Tick" && !m.HasParameters);
        var move = tick.Body.Instructions.Single(i => i.Operand is MethodReference call &&
            call.DeclaringType.Name == "MissileMover" && call.Name == "Tick");
        var next = move.Next;
        var il = tick.Body.GetILProcessor();
        var mover = (FieldReference)move.Previous.Operand;
        var endPosition = module.Types.Single(t => t.Name == "MissileMover").Methods
            .Single(m => m.Name == "get_EndPosition");
        var before = new VariableDefinition(endPosition.ReturnType);
        tick.Body.Variables.Add(before);
        var movementStart = move.Previous.Previous;
        var enabled = screen.Methods.Single(m => m.Name == "HasActive");
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Call, enabled));
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Brfalse, movementStart));
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Ldarg_0));
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Ldfld, mover));
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Callvirt, endPosition));
        il.InsertBefore(movementStart, Instruction.Create(OpCodes.Stloc, before));
        // Insert immediately after movement and before the remaining native tick work.
        var checks = new List<Instruction> {
            Instruction.Create(OpCodes.Call, enabled),
            Instruction.Create(OpCodes.Brfalse, next),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Call, missile.Methods.Single(m => m.Name == "get_Guidance")),
            Instruction.Create(OpCodes.Ldc_I4_4),
            Instruction.Create(OpCodes.Beq, next),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Callvirt, projectile.Methods.Single(m => m.Name == "EDJIGDGMFOF")),
            Instruction.Create(OpCodes.Brfalse, next),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, missile.Fields.Single(f => f.Name == "missileType")),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Callvirt, projectile.Methods.Single(m => m.Name == "HAAMBEHGNDI")),
            Instruction.Create(OpCodes.Ldloc, before),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Ldfld, mover),
            Instruction.Create(OpCodes.Callvirt, endPosition),
            Instruction.Create(OpCodes.Call, screen.Methods.Single(m => m.Name == "Intercept")),
            Instruction.Create(OpCodes.Brfalse, next),
            Instruction.Create(OpCodes.Ldarg_0),
            Instruction.Create(OpCodes.Callvirt, projectile.Methods.Single(m => m.Name == "DELEDBGFLCP")),
            Instruction.Create(OpCodes.Ret)
        };
        foreach (var instruction in checks) il.InsertBefore(next, instruction);
        foreach (var branch in tick.Body.Instructions.Where(i => i.OpCode.OperandType == OperandType.ShortInlineBrTarget))
        {
            var name = branch.OpCode.Name.Replace(".s", "");
            branch.OpCode = typeof(OpCodes).GetFields().Where(f => f.FieldType == typeof(OpCode)).Select(f => (OpCode)f.GetValue(null)).Single(o => o.Name == name);
        }
        Console.WriteLine("Hooked directional missile screens into the missile movement tick");
    }

    static void InjectVortexMovement(ModuleDefinition module, TypeDefinition vortex)
    {
        var ship = module.Types.Single(t => t.Name == "ShipInfo");
        var tick = ship.Methods.Single(m => m.Name == "Tick" && !m.HasParameters);
        var move = tick.Body.Instructions.Single(i => i.Operand is MethodReference call &&
            call.DeclaringType.Name == "MovementAgent" && call.Name == "Tick");
        var agent = (FieldReference)move.Previous.Operand;
        var il = tick.Body.GetILProcessor();
        var loadShip = Instruction.Create(OpCodes.Ldarg_0);
        var loadShipAgain = Instruction.Create(OpCodes.Ldarg_0);
        var loadAgent = Instruction.Create(OpCodes.Ldfld, agent);
        il.InsertAfter(move, loadShip);
        il.InsertAfter(loadShip, loadShipAgain);
        il.InsertAfter(loadShipAgain, loadAgent);
        il.InsertAfter(loadAgent, Instruction.Create(OpCodes.Call, vortex.Methods.Single(m => m.Name == "ApplyMovementPull")));
        Console.WriteLine("Hooked Vortex Crush into the ship movement tick");
    }

    static void InjectRepairDroneHooks(ModuleDefinition module, TypeDefinition helper)
    {
        AllowDroneSelfTarget(module, "GetRepairHullTargets");
        var repair = module.Types.Single(t => t.Name == "HullRepairModule");
        var drone = module.Types.Single(t => t.Name == "HullRepairDrone");
        var canTarget = repair.Methods.Single(m => m.Name == "CanTargetAlly");
        var hullRead = canTarget.Body.Instructions.Single(i =>
            i.Operand is MethodReference m && m.Name == "get_HullPoints");
        var tail = hullRead.Previous;
        var targetIl = canTarget.Body.GetILProcessor();
        while (tail.Next != null) targetIl.Remove(tail.Next);
        tail.OpCode = OpCodes.Ldarg_0;
        targetIl.Append(Instruction.Create(OpCodes.Ldarg_1));
        targetIl.Append(Instruction.Create(OpCodes.Call, helper.Methods.Single(m => m.Name == "HasRepairDamage")));
        targetIl.Append(Instruction.Create(OpCodes.Ret));

        var apply = helper.Methods.Single(m => m.Name == "ApplyRepair");
        int sites = 0;
        foreach (var method in drone.Methods.Where(m => m.HasBody))
        {
            var il = method.Body.GetILProcessor();
            foreach (var call in method.Body.Instructions.Where(i =>
                i.Operand is MethodReference m && m.DeclaringType.Name == "ShipInfo" && m.Name == "RepairHull").ToArray())
            {
                // Keep the call instruction as a branch target and preserve the original stack arguments.
                call.OpCode = OpCodes.Ldarg_0;
                call.Operand = null;
                il.InsertAfter(call, Instruction.Create(OpCodes.Call, apply));
                method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 5);
                sites++;
            }
        }
        if (sites == 0) throw new InvalidOperationException("no HullRepairDrone hull repair calls found");

        var action = module.Types.Single(t => t.Name == "HullRepairAction");
        var platingAction = module.Types.Single(t => t.Name == "DeployPlatingAction");
        var platingText = platingAction.Methods.Single(m => m.Name == "get_ShipInfoPanelText");
        var panelText = new MethodDefinition(platingText.Name, platingText.Attributes, platingText.ReturnType);
        action.Methods.Add(panelText);
        var textIl = panelText.Body.GetILProcessor();
        // The native formatter calls virtual Text and CounterDetails, so it works for both resources.
        foreach (var instruction in platingText.Body.Instructions)
        {
            if (instruction.Operand is string literal) textIl.Emit(instruction.OpCode, literal);
            else if (instruction.Operand is MethodReference method) textIl.Emit(instruction.OpCode, method);
            else if (instruction.Operand is FieldReference field) textIl.Emit(instruction.OpCode, field);
            else if (instruction.Operand is TypeReference type) textIl.Emit(instruction.OpCode, type);
            else if (instruction.Operand == null) textIl.Emit(instruction.OpCode);
            else throw new InvalidOperationException("Unexpected Deploy Plating button formatter instruction: " + instruction);
        }
        var nativeBank = helper.Methods.Single(m => m.Name == "NativeBank");
        foreach (var method in action.Methods.Where(m => m.HasBody))
            foreach (var lookup in method.Body.Instructions.Where(i =>
                i.Operand is GenericInstanceMethod m && m.Name == "LKKHJFMPODB" &&
                m.GenericArguments.Count == 1 && m.GenericArguments[0].Name == repair.Name))
                lookup.Operand = nativeBank;

        var ship = module.Types.Single(t => t.Name == "ShipInfo");
        var nativeGetter = ship.Methods.Single(m => m.Name == "get_HullRepairModule");
        var getterIl = nativeGetter.Body.GetILProcessor();
        var getterStart = nativeGetter.Body.Instructions[0];
        getterIl.InsertBefore(getterStart, Instruction.Create(OpCodes.Ldarg_0));
        getterIl.InsertBefore(getterStart, Instruction.Create(OpCodes.Call, nativeBank));
        getterIl.InsertBefore(getterStart, Instruction.Create(OpCodes.Ret));
        var actionModule = action.Fields.Single(f => f.FieldType.Name == repair.Name);
        var label = helper.Methods.Single(m => m.Name == "RepairLabel");
        foreach (var method in action.Methods.Where(m => m.Name == "get_Text" || m.Name == "get_DefaultText"))
        {
            var il = method.Body.GetILProcessor();
            foreach (var textCall in method.Body.Instructions.Where(i =>
                i.Operand is MethodReference m && m.Name == "GetItem" &&
                i.Previous.Operand is int id && id == 0x37d).ToArray())
            {
                var loadThis = Instruction.Create(OpCodes.Ldarg_0);
                var load = Instruction.Create(OpCodes.Ldfld, actionModule);
                var call = Instruction.Create(OpCodes.Call, label);
                il.InsertAfter(textCall, loadThis);
                il.InsertAfter(loadThis, load);
                il.InsertAfter(load, call);
            }
        }

        var button = module.Types.Single(t => t.Name == "RepairHullDronesSlotButton");
        var update = button.Methods.Single(m => m.Name == "UpdateInfo");
        var refresh = button.Methods.Single(m => m.Name == "LABAAHNGOOI");
        var refreshIl = refresh.Body.GetILProcessor();
        var refreshStart = refresh.Body.Instructions[0];
        refreshIl.InsertBefore(refreshStart, Instruction.Create(OpCodes.Ldarg_1));
        refreshIl.InsertBefore(refreshStart, Instruction.Create(OpCodes.Isinst, drone));
        refreshIl.InsertBefore(refreshStart, Instruction.Create(OpCodes.Brtrue, refreshStart));
        refreshIl.InsertBefore(refreshStart, Instruction.Create(OpCodes.Ret));
        var updateIl = update.Body.GetILProcessor();
        var updateStart = update.Body.Instructions[0];
        updateIl.InsertBefore(updateStart, Instruction.Create(OpCodes.Ldarg_2));
        updateIl.InsertBefore(updateStart, Instruction.Create(OpCodes.Brtrue, updateStart));
        updateIl.InsertBefore(updateStart, Instruction.Create(OpCodes.Ret));
        Console.WriteLine("Injected armour repair drone mode and repair-widget guards (" + sites + " repair calls)");
    }

    static void AllowThreeByTwoResolutions(ModuleDefinition module)
    {
        var panel = module.Types.Single(t => t.Name == "OptionsPanel");
        if (panel.Methods.Any(m => m.Name == "GetThreeByTwoAspectLimit")) return;
        var limit = panel.Fields.Single(f => f.Name == "aspectRatioMax");
        var reads = panel.Methods.Where(m => m.HasBody).SelectMany(m => m.Body.Instructions)
            .Where(i => i.OpCode == OpCodes.Ldfld && i.Operand is FieldReference field &&
                field.FullName == limit.FullName).ToList();
        if (reads.Count == 0) throw new InvalidOperationException("could not find the graphics resolution filter");

        // The scene can override the constructor default through its serialized field.
        // Raise the effective limit at the read site and keep larger scene limits.
        var method = new MethodDefinition("GetThreeByTwoAspectLimit",
            MethodAttributes.Private | MethodAttributes.Static, module.TypeSystem.Single);
        method.Parameters.Add(new ParameterDefinition("panel", ParameterAttributes.None, panel));
        panel.Methods.Add(method);
        var il = method.Body.GetILProcessor();
        il.Emit(OpCodes.Ldarg_0);
        il.Emit(OpCodes.Ldfld, limit);
        il.Emit(OpCodes.Ldc_R4, 2f / 3f);
        il.Emit(OpCodes.Call, module.ImportReference(typeof(Math).GetMethod("Max", new[] { typeof(float), typeof(float) })));
        il.Emit(OpCodes.Ret);
        foreach (var read in reads)
        {
            read.OpCode = OpCodes.Call;
            read.Operand = method;
        }
    }

    /// <summary>Cecil does not widen short branches when inserted code pushes their target out of range.</summary>
    static void WidenBranches(MethodDefinition method)
    {
        foreach (var i in method.Body.Instructions)
            switch (i.OpCode.Code)
            {
                case Code.Br_S: i.OpCode = OpCodes.Br; break;
                case Code.Brtrue_S: i.OpCode = OpCodes.Brtrue; break;
                case Code.Brfalse_S: i.OpCode = OpCodes.Brfalse; break;
                case Code.Beq_S: i.OpCode = OpCodes.Beq; break;
                case Code.Bne_Un_S: i.OpCode = OpCodes.Bne_Un; break;
                case Code.Bge_S: i.OpCode = OpCodes.Bge; break;
                case Code.Bge_Un_S: i.OpCode = OpCodes.Bge_Un; break;
                case Code.Bgt_S: i.OpCode = OpCodes.Bgt; break;
                case Code.Bgt_Un_S: i.OpCode = OpCodes.Bgt_Un; break;
                case Code.Ble_S: i.OpCode = OpCodes.Ble; break;
                case Code.Ble_Un_S: i.OpCode = OpCodes.Ble_Un; break;
                case Code.Blt_S: i.OpCode = OpCodes.Blt; break;
                case Code.Blt_Un_S: i.OpCode = OpCodes.Blt_Un; break;
                case Code.Leave_S: i.OpCode = OpCodes.Leave; break;
            }
    }

    /// <summary>Runs code before every return. Each ret instruction object becomes the first inserted instruction, so
    /// branches and exception-handler ends that point at it still work.</summary>
    static void BeforeReturns(MethodDefinition method, Func<Instruction[]> code)
    {
        WidenBranches(method);
        var il = method.Body.GetILProcessor();
        foreach (var ret in method.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToList())
        {
            var added = code();
            ret.OpCode = added[0].OpCode;
            ret.Operand = added[0].Operand;
            var last = ret;
            foreach (var instruction in added.Skip(1).Concat(new[] { Instruction.Create(OpCodes.Ret) }))
            {
                il.InsertAfter(last, instruction);
                last = instruction;
            }
        }
    }

    /// <summary>Puts code at an instruction's place: the instruction object becomes the first inserted instruction and
    /// its own opcode moves after the code, so branches and exception-handler bounds that pointed at it reach the code
    /// first.</summary>
    static void InsertAt(MethodDefinition method, Instruction target, Instruction[] code)
    {
        var il = method.Body.GetILProcessor();
        var moved = Instruction.Create(OpCodes.Nop);
        moved.OpCode = target.OpCode;
        moved.Operand = target.Operand;
        target.OpCode = code[0].OpCode;
        target.Operand = code[0].Operand;
        var last = target;
        foreach (var instruction in code.Skip(1).Concat(new[] { moved }))
        {
            il.InsertAfter(last, instruction);
            last = instruction;
        }
    }

    /// <summary>Splits BattleSimulation.EMMIMKAJMCB (the battle tick, section 0) into timed parts: sections 10–14 of
    /// CustomPerformanceLog. Anchors are offsets in the 1.5.113 method, checked by opcode; the turret and ship loops
    /// between them are already timed per call (sections 2 and 1).</summary>
    static void InjectSimulationTickParts(ModuleDefinition module, TypeDefinition helper, MethodDefinition tick)
    {
        var begin = helper.Methods.Single(m => m.Name == "Begin");
        var end = helper.Methods.Single(m => m.Name == "End");
        Func<int, Code, Instruction> at = (offset, code) =>
        {
            var found = tick.Body.Instructions.SingleOrDefault(i => i.Offset == offset);
            if (found == null || found.OpCode.Code != code)
                throw new InvalidOperationException("BattleSimulation.EMMIMKAJMCB differs from 1.5.113 at IL_" + offset.ToString("x4"));
            return found;
        };
        var publish = at(0x22c, Code.Callvirt);
        if (((MethodReference)publish.Operand).Name != "Publish")
            throw new InvalidOperationException("BattleSimulation.EMMIMKAJMCB: no GameEvents.Publish at IL_022c");
        var first = tick.Body.Instructions[0];
        var afterOrders = at(0x4f, Code.Ldc_I4_0);          // after the order loop (keys of the command dictionary)
        var afterExecutors = at(0x93, Code.Ldc_I4_0);       // after the running-executor loop (salvos, moves...)
        var lateExecutors = at(0x17b, Code.Ldc_I4_0);       // after the ship loop: the second executor list
        var tickEvent = at(0x219, Code.Ldarg_0);            // GameEvents.Publish of the tick event
        var afterEvent = at(0x231, Code.Ldarg_0);
        var ending = at(0x266, Code.Ldarg_0);               // OCPGIFNFIDF, the end-of-tick call
        var ret = at(0x26c, Code.Ret);
        WidenBranches(tick);
        var starts = new VariableDefinition[15];
        for (int section = 10; section <= 14; section++) { starts[section] = new VariableDefinition(module.TypeSystem.Int64); tick.Body.Variables.Add(starts[section]); }
        tick.Body.InitLocals = true;
        Func<int, Instruction[]> open = section => new[] {
            Instruction.Create(OpCodes.Ldc_I4, section), Instruction.Create(OpCodes.Call, begin), Instruction.Create(OpCodes.Stloc, starts[section]) };
        Func<int, Instruction[]> close = section => new[] {
            Instruction.Create(OpCodes.Ldc_I4, section), Instruction.Create(OpCodes.Ldloc, starts[section]), Instruction.Create(OpCodes.Call, end) };
        InsertAt(tick, first, open(10));
        InsertAt(tick, afterOrders, close(10).Concat(open(11)).ToArray());
        InsertAt(tick, afterExecutors, close(11));
        InsertAt(tick, lateExecutors, open(12));
        InsertAt(tick, tickEvent, close(12).Concat(open(13)).ToArray());
        InsertAt(tick, afterEvent, close(13));
        InsertAt(tick, ending, open(14));
        InsertAt(tick, ret, close(14));
    }

    /// <summary>Replay rounds kept in memory (dll_modules/CustomReplayMemory.cs): RecorderAgent.maxPreloadedRounds is
    /// replaced by CustomReplayMemory.PreloadedRounds(its value) before each method that reads it.</summary>
    static void InjectReplayMemory(ModuleDefinition module, TypeDefinition helper)
    {
        var recorder = module.Types.Single(t => t.Name == "RecorderAgent");
        var field = recorder.Fields.Single(f => f.Name == "maxPreloadedRounds");
        var rounds = helper.Methods.Single(m => m.Name == "PreloadedRounds");
        var readers = recorder.Methods.Where(m => m.HasBody && m.Body.Instructions.Any(i => i.OpCode == OpCodes.Ldfld && i.Operand == field)).ToList();
        if (!readers.Any(m => m.Name == "UnloadRoundsIfOverMaximum"))
            throw new InvalidOperationException("RecorderAgent.UnloadRoundsIfOverMaximum no longer reads maxPreloadedRounds");
        foreach (var method in readers)
        {
            InsertAt(method, method.Body.Instructions[0], new[] {
                Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldarg_0), Instruction.Create(OpCodes.Ldfld, field),
                Instruction.Create(OpCodes.Call, rounds), Instruction.Create(OpCodes.Stfld, field) });
            method.Body.MaxStackSize = Math.Max(method.Body.MaxStackSize, 3);
        }
        Console.WriteLine("Hooked the replay round limit into " + string.Join(", ", readers.Select(m => m.Name)));
    }

    /// <summary>Battle timing harness (dll_modules/CustomPerformanceLog.cs): the frame hook, the end-of-battle hook, and
    /// Begin / End around each measured method. Section numbers match CustomPerformanceLog.SectionName.</summary>
    static void InjectPerformanceLog(ModuleDefinition module, TypeDefinition helper)
    {
        var begin = helper.Methods.Single(m => m.Name == "Begin");
        var end = helper.Methods.Single(m => m.Name == "End");
        var sections = new[] {
            new { Number = 0, Type = "BattleSimulation", Method = "EMMIMKAJMCB" },
            new { Number = 1, Type = "ShipInfo", Method = "Tick" },
            new { Number = 2, Type = "TurretBattery", Method = "Tick" },
            new { Number = 3, Type = "Missile", Method = "Tick" },
            new { Number = 3, Type = "MultiSplitMissile", Method = "Tick" },
            new { Number = 4, Type = "PCMDetector", Method = "Detect" },
            new { Number = 5, Type = "FlakField", Method = "Tick" },
            new { Number = 6, Type = "MissileManager", Method = "SpawnMissile" },
            new { Number = 7, Type = "Missile", Method = "Update" },
            new { Number = 7, Type = "MultiSplitMissile", Method = "Update" },
            new { Number = 8, Type = "ProjectileManager", Method = "Update" },
            new { Number = 9, Type = "RecorderAgent", Method = "Update" } };
        InjectSimulationTickParts(module, helper, module.Types.Single(t => t.Name == "BattleSimulation").Methods.Single(m => m.Name == "EMMIMKAJMCB"));
        foreach (var section in sections)
        {
            var method = module.Types.Single(t => t.Name == section.Type).Methods.Single(m => m.Name == section.Method);
            var start = new VariableDefinition(module.TypeSystem.Int64);
            BeforeReturns(method, () => new[] {
                Instruction.Create(OpCodes.Ldc_I4, section.Number),
                Instruction.Create(OpCodes.Ldloc, start),
                Instruction.Create(OpCodes.Call, end) });
            method.Body.Variables.Add(start);
            method.Body.InitLocals = true;
            var il = method.Body.GetILProcessor();
            var first = method.Body.Instructions[0];
            il.InsertBefore(first, Instruction.Create(OpCodes.Ldc_I4, section.Number));
            il.InsertBefore(first, Instruction.Create(OpCodes.Call, begin));
            il.InsertBefore(first, Instruction.Create(OpCodes.Stloc, start));
        }

        var simulation = module.Types.Single(t => t.Name == "BattleSimulation");
        var update = simulation.Methods.Single(m => m.Name == "Update" && !m.HasParameters);
        WidenBranches(update);
        var updateIl = update.Body.GetILProcessor();
        var entry = update.Body.Instructions[0];
        updateIl.InsertBefore(entry, Instruction.Create(OpCodes.Ldarg_0));
        updateIl.InsertBefore(entry, Instruction.Create(OpCodes.Ldfld, simulation.Fields.Single(f => f.Name == "DJJFHFPJHHE")));
        updateIl.InsertBefore(entry, Instruction.Create(OpCodes.Call, helper.Methods.Single(m => m.Name == "Frame")));
        var close = helper.Methods.Single(m => m.Name == "Close");
        BeforeReturns(simulation.Methods.Single(m => m.Name == "OnDestroy"), () => new[] { Instruction.Create(OpCodes.Call, close) });
        Console.WriteLine("Hooked the battle performance log into " + sections.Length + " methods");
    }

    static void Main(string[] args)
    {
        var resolver = new DefaultAssemblyResolver();
        resolver.AddSearchDirectory(args[3]);
        var rp = new ReaderParameters { InMemory = true, AssemblyResolver = resolver };
        var target = AssemblyDefinition.ReadAssembly(args[0], rp);
        var source = AssemblyDefinition.ReadAssembly(args[1], rp);
        if (args.Length < 5)
            throw new ArgumentException("usage: merge_custom_modules.exe TARGET SOURCE OUTPUT REFERENCES TYPE_NAME");
        var srcType = source.MainModule.Types.Single(t => t.Name == args[4]);
        var mod = target.MainModule;
        var destType = mod.Types.SingleOrDefault(t => t.FullName == srcType.FullName);
        bool updating = args.Length == 6 && args[5] == "--update";
        if (updating != (destType != null))
            throw new InvalidOperationException("unexpected update mode for " + srcType.FullName);
        if (!updating)
        {
            destType = new TypeDefinition(srcType.Namespace, srcType.Name, srcType.Attributes,
                ImportType(srcType.BaseType, mod, srcType, null));
            mod.Types.Add(destType);
            CopyAttrs(srcType, destType, mod);
        }

        foreach (var implementation in srcType.Interfaces)
        {
            if (!destType.Interfaces.Any(existing => existing.InterfaceType.FullName == implementation.InterfaceType.FullName))
                destType.Interfaces.Add(new InterfaceImplementation(ImportType(implementation.InterfaceType, mod, srcType, destType)));
        }

        foreach (var f in srcType.Fields)
        {
            if (destType.Fields.Any(field => field.Name == f.Name)) continue;
            var nf = new FieldDefinition(f.Name, f.Attributes, ImportType(f.FieldType, mod, srcType, destType));
            if (f.HasConstant) nf.Constant = f.Constant;
            CopyAttrs(f, nf, mod);
            destType.Fields.Add(nf);
        }
        foreach (var m in srcType.Methods)
        {
            string name = MethodName(m, srcType, mod);
            if (destType.Methods.Any(method => method.Name == name && method.Parameters.Count == m.Parameters.Count)) continue;
            var nm = new MethodDefinition(name, m.Attributes, ImportType(m.ReturnType, mod, srcType, destType));
            nm.ImplAttributes = m.ImplAttributes;
            foreach (var p in m.Parameters) nm.Parameters.Add(new ParameterDefinition(p.Name, p.Attributes, ImportType(p.ParameterType, mod, srcType, destType)));
            CopyAttrs(m, nm, mod);
            destType.Methods.Add(nm);
        }
        foreach (var m in srcType.Methods.Where(x => x.HasBody))
        {
            var dest = destType.Methods.Single(x => x.Name == MethodName(m, srcType, mod) && x.Parameters.Count == m.Parameters.Count);
            var body = new MethodBody(dest) { InitLocals = m.Body.InitLocals, MaxStackSize = m.Body.MaxStackSize };
            dest.Body = body;
            foreach (var v in m.Body.Variables) body.Variables.Add(new VariableDefinition(ImportType(v.VariableType, mod, srcType, destType)));
            var map = new Dictionary<Instruction, Instruction>();
            foreach (var i in m.Body.Instructions) { var ni = Instruction.Create(OpCodes.Nop); ni.OpCode = i.OpCode; map[i] = ni; body.Instructions.Add(ni); }
            for (int idx = 0; idx < m.Body.Instructions.Count; idx++)
            {
                var old = m.Body.Instructions[idx]; var ni = body.Instructions[idx]; var o = old.Operand;
                if (o is Instruction targetI) ni.Operand = map[targetI];
                else if (o is Instruction[] targets) ni.Operand = targets.Select(x => map[x]).ToArray();
                else if (o is TypeReference tr) ni.Operand = ImportType(tr, mod, srcType, destType);
                else if (o is MethodReference mr) ni.Operand = ImportMethod(mr, mod, srcType, destType);
                else if (o is FieldReference fr)
                {
                    if (fr.DeclaringType.FullName == srcType.FullName)
                        ni.Operand = destType.Fields.Single(f => f.Name == fr.Name);
                    else
                    {
                        var localType = FindType(mod, fr.DeclaringType.FullName);
                        var localField = localType == null ? null : localType.Fields.FirstOrDefault(f => f.Name == fr.Name);
                        ni.Operand = localField == null ? mod.ImportReference(fr) : localField;
                    }
                }
                else if (o is CallSite cs) { var c = new CallSite(ImportType(cs.ReturnType, mod, srcType, destType)); foreach (var p in cs.Parameters) c.Parameters.Add(new ParameterDefinition(ImportType(p.ParameterType, mod, srcType, destType))); ni.Operand = c; }
                else ni.Operand = o;
            }
            foreach (var h in m.Body.ExceptionHandlers)
                body.ExceptionHandlers.Add(new ExceptionHandler(h.HandlerType) { CatchType = h.CatchType == null ? null : ImportType(h.CatchType, mod, srcType, destType), TryStart=map[h.TryStart], TryEnd=h.TryEnd==null?null:map[h.TryEnd], HandlerStart=map[h.HandlerStart], HandlerEnd=h.HandlerEnd==null?null:map[h.HandlerEnd], FilterStart=h.FilterStart==null?null:map[h.FilterStart] });
        }
        if (srcType.Name == "CustomInstantPlatingAction" || srcType.Name == "CustomEmpPulseAction" || srcType.Name == "CustomTargetedEmpAction" || srcType.Name == "CustomArmourRepairDroneAction" || srcType.Name == "CustomVortexCrushAction" || srcType.Name == "CustomMissileScreenAction")
        {
            var actionBase = mod.Types.Single(t => t.Name == "ActionBase");
            destType.IsAbstract = false;
            destType.IsSealed = true;
            foreach (var property in srcType.Properties)
            {
                var parent = actionBase.Properties.Single(p => p.Name == property.Name).GetMethod;
                var method = destType.Methods.Single(m => m.Name == parent.Name);
                if (!method.Overrides.Any(o => o.FullName == parent.FullName)) method.Overrides.Add(parent);
            }
        }
        if (srcType.Name == "CustomMagazineCapacityModule")
            InjectMagazineCapacityHooks(mod, destType);
        if (srcType.Name == "CustomBattleHud" && !updating) InjectBattleHud(mod, destType);
        if (srcType.Name == "CustomRepairBaySlots" && !updating)
            InjectRepairBaySlotHooks(mod, destType);
        if (srcType.Name == "CustomSkirmishFleetCap" && !updating)
            InjectSkirmishFleetCap(mod, destType);
        if (srcType.Name == "CustomCommanderStatModifiers")
            InjectCommanderStatModifierHooks(mod, destType);
        if (srcType.Name == "CustomSubsystemModifiers")
            InjectSubsystemModifierHooks(mod, destType);
        if (srcType.Name == "CustomModuleSubsystems")
            InjectModuleSubsystemHooks(mod, destType);
        if (srcType.Name == "CustomCommanderAbilityLevels")
            InjectCommanderAbilityLevelHooks(mod, destType);
        if (srcType.Name == "CustomStealthFallback")
            InjectStealthFallbackHooks(mod, destType);
        if (srcType.Name == "CustomJamming")
            InjectJammingHooks(mod, destType);
        if (srcType.Name == "CustomCampaignRefit")
        {
            if (!updating) InjectCampaignRefit(mod, destType);
            InjectTimedCampaignRefit(mod, destType);
        }
        if (srcType.Name == "CustomDroneResupplyModule" && !updating)
            AllowDroneSelfTarget(mod, "GetDeployPlatingTargets");
        if (srcType.Name == "CustomMissileScreenModule" && !updating) InjectMissileScreen(mod, destType);
        if (srcType.Name == "CustomVortexCrushModule" && !updating) InjectVortexMovement(mod, destType);
        if (srcType.Name == "CustomArmourRepairDrones" && !updating)
            InjectRepairDroneHooks(mod, destType);
        if (srcType.Name == "CustomPerformanceLog" && !updating)
            InjectPerformanceLog(mod, destType);
        if (srcType.Name == "CustomReplayMemory" && !updating)
            InjectReplayMemory(mod, destType);
        // Every reference must point into the merged DLL: one left pointing at the temporary CustomModules assembly
        // (e.g. an array initializer's <PrivateImplementationDetails> data, which is not copied) throws
        // "Could not load file or assembly 'CustomModules'" in game, wherever that code runs.
        var leftover = new List<string>();
        foreach (var type in mod.GetTypes())
            foreach (var method in type.Methods.Where(m => m.HasBody))
                foreach (var ins in method.Body.Instructions)
                {
                    var member = ins.Operand as MemberReference;
                    var owner = member == null ? null : (member as TypeReference) ?? member.DeclaringType;
                    var scope = owner == null ? null : owner.Scope as AssemblyNameReference;
                    if (scope != null && scope.Name == source.Name.Name)
                        leftover.Add(type.FullName + "::" + method.Name + " -> " + member.FullName);
                }
        if (leftover.Count > 0)
            throw new InvalidOperationException("the merged DLL still references " + source.Name.Name + " (avoid array initializers in dll_modules):\n  " +
                                                string.Join("\n  ", leftover.Take(10)));
        foreach (var unused in mod.AssemblyReferences.Where(r => r.Name == source.Name.Name).ToList())
            mod.AssemblyReferences.Remove(unused);
        if (mod.Types.Any(t => t.Name == "CustomMagazineCapacityModule"))
        {
            FixMissileSalvoCancellation(mod);
            FitMercurySalvoToRound(mod);
        }
        AllowThreeByTwoResolutions(mod);
        target.Write(args[2]);
        Console.WriteLine("Merged " + destType.FullName + " into " + args[2]);
    }
}
