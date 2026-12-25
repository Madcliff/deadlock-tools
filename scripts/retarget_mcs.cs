using System;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

// Lets Mono's C# compiler run on the .NET Framework that Windows includes. mcs 6.12 is built against Mono's own newer
// class library, so on Windows it stops with a MissingMethodException. This swaps the few members .NET 4 lacks:
// String.Split/TrimStart/TrimEnd(char) and Array.Reverse<T>, and looks for Stack<T> in System.dll.
// Written in C# 5: scripts/build_dll_tools.py compiles it on Windows with the compiler of the .NET Framework.
//
// usage: retarget_mcs INPUT_EXE OUTPUT_EXE
public static class RetargetMcs
{
    static void Main(string[] args)
    {
        var module = ModuleDefinition.ReadModule(args[0], new ReaderParameters { InMemory = true });
        var system = module.AssemblyReferences.Single(r => r.Name == "System");
        foreach (var type in module.GetTypeReferences().Where(t => t.FullName == "System.Collections.Generic.Stack`1"))
            type.Scope = system;

        var helper = new TypeDefinition("", "NetFrameworkString", TypeAttributes.Abstract | TypeAttributes.Sealed, module.TypeSystem.Object);
        int changed = 0;
        foreach (var method in module.GetTypes().ToList().SelectMany(t => t.Methods).Where(m => m.HasBody))
            foreach (var instruction in method.Body.Instructions)
            {
                var call = instruction.Operand as MethodReference;
                if (call == null) continue;
                MethodReference replacement = null;
                string owner = call.DeclaringType.FullName;
                if (owner == "System.String" && (call.Name == "Split" || call.Name == "TrimStart" || call.Name == "TrimEnd") &&
                    call.Parameters.Count > 0 && call.Parameters[0].ParameterType.FullName == "System.Char")
                    replacement = CharOverload(module, helper, call);
                else if (owner == "System.Array" && call.Name == "Reverse" && call is GenericInstanceMethod)
                {
                    replacement = new MethodReference("Reverse", module.TypeSystem.Void, call.DeclaringType);
                    replacement.Parameters.Add(new ParameterDefinition(call.DeclaringType));
                    for (int index = 1; index < call.Parameters.Count; index++)
                        replacement.Parameters.Add(new ParameterDefinition(module.TypeSystem.Int32));
                }
                if (replacement == null) continue;
                instruction.OpCode = OpCodes.Call;
                instruction.Operand = replacement;
                changed++;
            }
        module.Types.Add(helper);
        module.Assembly.Name.PublicKey = new byte[0];                  // the old signature no longer fits
        module.Attributes &= ~ModuleAttributes.StrongNameSigned;
        module.Write(args[1]);
        Console.WriteLine("Retargeted " + changed + " calls to the .NET Framework");
    }

    // static R Name(string text, char c, ...) { return text.Name(new[] { c }, ...); }
    static MethodReference CharOverload(ModuleDefinition module, TypeDefinition helper, MethodReference call)
    {
        var existing = helper.Methods.FirstOrDefault(m => m.Name == call.Name);
        if (existing != null) return existing;
        var target = new MethodReference(call.Name, call.ReturnType, call.DeclaringType) { HasThis = true };
        target.Parameters.Add(new ParameterDefinition(new ArrayType(module.TypeSystem.Char)));
        var method = new MethodDefinition(call.Name, MethodAttributes.Static | MethodAttributes.Assembly, call.ReturnType);
        method.Parameters.Add(new ParameterDefinition(module.TypeSystem.String));
        method.Parameters.Add(new ParameterDefinition(module.TypeSystem.Char));
        var il = method.Body.GetILProcessor();
        il.Emit(OpCodes.Ldarg_0);
        il.Emit(OpCodes.Ldc_I4_1);
        il.Emit(OpCodes.Newarr, module.TypeSystem.Char);
        il.Emit(OpCodes.Dup);
        il.Emit(OpCodes.Ldc_I4_0);
        il.Emit(OpCodes.Ldarg_1);
        il.Emit(OpCodes.Stelem_I2);
        if (call.Parameters.Count > 1)
        {
            target.Parameters.Add(new ParameterDefinition(call.Parameters[1].ParameterType));
            method.Parameters.Add(new ParameterDefinition(call.Parameters[1].ParameterType));
            il.Emit(OpCodes.Ldarg_2);
        }
        il.Emit(OpCodes.Callvirt, target);
        il.Emit(OpCodes.Ret);
        helper.Methods.Add(method);
        return method;
    }
}
