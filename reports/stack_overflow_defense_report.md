# Agentic AI Memory Safety Defense Report

Input source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c`
Patched source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\stack_overflow_patched.c`

## Executive Summary

The defense pipeline found 1 likely memory-safety issue(s).
Before verification: ==35904==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x0086e710f9c8 at pc 0x7ffc861a85b8 bp 0x0086e710f0e0 sp 0x0086e710f128
After verification: AddressSanitizer did not report a memory error.

## Findings

### Finding 1: stack buffer overflow / unchecked string copy

- Source line: 7
- Evidence: strcpy copies 23 bytes into name[8].
- Why dangerous: If the input is longer than the destination buffer, bytes overwrite adjacent stack memory and may corrupt control data.
- Course connection: As mentioned in the lecture, buffer overflows are memory-corruption bugs that can corrupt values or hijack control flow.
- Patch strategy: Replace strcpy with snprintf so the destination size is enforced.

## Before: ASan Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\stack_overflow_asan.exe
exit code: 0
C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c:7:5: warning: 'strcpy' is deprecated: This function or variable may be unsafe. Consider using strcpy_s instead. To disable deprecation, use _CRT_SECURE_NO_WARNINGS. See online help for details. [-Wdeprecated-declarations]
    7 |     strcpy(name, "this input is too long");
      |     ^
C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt\string.h:130:1: note: 'strcpy' has been explicitly marked deprecated here
  130 | __DEFINE_CPP_OVERLOAD_STANDARD_FUNC_0_1(
      | ^
C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt\corecrt.h:874:5: note: expanded from macro '__DEFINE_CPP_OVERLOAD_STANDARD_FUNC_0_1'
  874 |     __DEFINE_CPP_OVERLOAD_STANDARD_FUNC_0_1_EX(_ReturnType, _ReturnPolicy, _DeclSpec, _FuncName, _FuncName##_s, _DstType, _SalAttributeDst, _DstType, _Dst, _TType1, _TArg1)
      |     ^
C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt\corecrt.h:1933:17: note: expanded from macro '__DEFINE_CPP_OVERLOAD_STANDARD_FUNC_0_1_EX'
 1933 |                 _CRT_INSECURE_DEPRECATE(_SecureFuncName) _DeclSpec _ReturnType __cdecl _FuncName(_SalAttributeDst _DstType *_Dst, _TType1 _TArg1);
      |                 ^
C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Tools\MSVC\14.50.35717\include\vcruntime.h:368:55: note: expanded from macro '_CRT_INSECURE_DEPRECATE'
  368 |         #define _CRT_INSECURE_DEPRECATE(_Replacement) _CRT_DEPRECATE_TEXT(    \
      |                                                       ^
C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Tools\MSVC\14.50.35717\include\vcruntime.h:358:47: note: expanded from macro '_CRT_DEPRECATE_TEXT'
  358 | #define _CRT_DEPRECATE_TEXT(_Text) __declspec(deprecated(_Text))
      |                                               ^
C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c:7:5: warning: 'strcpy' will always overflow; destination buffer has size 8, but the source string has length 23 (including NUL byte) [-Wfortify-source]
    7 |     strcpy(name, "this input is too long");
      |     ^
2 warnings generated.

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\stack_overflow_asan.exe
exit code: 1
=================================================================
==35904==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x0086e710f9c8 at pc 0x7ffc861a85b8 bp 0x0086e710f0e0 sp 0x0086e710f128
WRITE of size 23 at 0x0086e710f9c8 thread T0
    #0 0x7ffc861a85b7  (C:\Program Files\LLVM\lib\clang\22\lib\windows\clang_rt.asan_dynamic-x86_64.dll+0x1800485b7)
    #1 0x7ff720ec2a39 in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c:7
    #2 0x7ff720ec343f in invoke_main D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:78
    #3 0x7ff720ec343f in __scrt_common_main_seh D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:288
    #4 0x7ffd923fe956  (C:\WINDOWS\System32\KERNEL32.DLL+0x18002e956)
    #5 0x7ffd93967c1b  (C:\WINDOWS\SYSTEM32\ntdll.dll+0x180087c1b)

Address 0x0086e710f9c8 is located in stack of thread T0 at offset 40 in frame
    #0 0x7ff720ec296f in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c:4

  This frame has 1 object(s):
    [32, 40) 'name' (line 5) <== Memory access at offset 40 overflows this variable
HINT: this may be a false positive if your program uses some custom stack unwind mechanism, swapcontext or vfork
      (longjmp, SEH and C++ exceptions *are* supported)
SUMMARY: AddressSanitizer: stack-buffer-overflow C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\stack_overflow.c:7 in main
Shadow bytes around the buggy address:
  0x0086e710f700: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710f780: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710f800: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710f880: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710f900: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
=>0x0086e710f980: 00 00 00 00 f1 f1 f1 f1 00[f3]f3 f3 00 00 00 00
  0x0086e710fa00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710fa80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710fb00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710fb80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x0086e710fc00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
Shadow byte legend (one shadow byte represents 8 application bytes):
  Addressable:           00
  Partially addressable: 01 02 03 04 05 06 07 
  Heap left redzone:       fa
  Freed heap region:       fd
  Stack left redzone:      f1
  Stack mid redzone:       f2
  Stack right redzone:     f3
  Stack after return:      f5
  Stack use after scope:   f8
  Global redzone:          f9
  Global init order:       f6
  Poisoned by user:        f7
  Container overflow:      fc
  Array cookie:            ac
  Intra object redzone:    bb
  ASan internal:           fe
  Left alloca redzone:     ca
  Right alloca redzone:    cb
==35904==ABORTING
```

## After: Patched Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\stack_overflow_patched.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\stack_overflow_patched_asan.exe
exit code: 0
(no output)

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\stack_overflow_patched_asan.exe
exit code: 0
hello this in
```

## Architecture

```text
C/C++ source
    |
    v
Static pattern scanner + AddressSanitizer runner
    |
    v
Finding classifier -> explanation generator -> patch generator
    |
    v
Patched source + ASan re-run + before/after report
```
