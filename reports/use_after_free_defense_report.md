# Agentic AI Memory Safety Defense Report

Input source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c`
Patched source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\use_after_free_patched.c`

## Executive Summary

The defense pipeline found 2 likely memory-safety issue(s).
Before verification: ==5088==ERROR: AddressSanitizer: heap-use-after-free on address 0x1184e7ea0130 at pc 0x7ffc861a1f78 bp 0x002e8518e7a0 sp 0x002e8518e7e8
After verification: AddressSanitizer did not report a memory error.

## Findings

### Finding 1: heap use-after-free

- Source line: 9
- Evidence: The program frees heap memory and later reads the same pointer.
- Why dangerous: After free, the allocator may reuse that memory for another object, so later reads or writes can corrupt unrelated state.
- Course connection: As mentioned in the lecture, use-after-free is one of the dangerous software weaknesses connected to memory corruption.
- Patch strategy: Use the data before free, then clear the pointer after releasing it.

### Finding 2: missing allocation failure check

- Source line: 6
- Evidence: malloc return value is used without checking whether allocation succeeded.
- Why dangerous: If allocation fails, dereferencing the pointer can crash the program or create denial-of-service behavior.
- Course connection: As discussed in memory-safety defenses, safer C code validates memory operations before dereferencing pointers.
- Patch strategy: Add a NULL check after malloc before using the pointer.

## Before: ASan Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\use_after_free_asan.exe
exit code: 0
C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c:7:5: warning: 'strcpy' is deprecated: This function or variable may be unsafe. Consider using strcpy_s instead. To disable deprecation, use _CRT_SECURE_NO_WARNINGS. See online help for details. [-Wdeprecated-declarations]
    7 |     strcpy(message, "ECE 202");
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
1 warning generated.

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\use_after_free_asan.exe
exit code: 1
=================================================================
==5088==ERROR: AddressSanitizer: heap-use-after-free on address 0x1184e7ea0130 at pc 0x7ffc861a1f78 bp 0x002e8518e7a0 sp 0x002e8518e7e8
READ of size 2 at 0x1184e7ea0130 thread T0
    #0 0x7ffc861a1f77  (C:\Program Files\LLVM\lib\clang\22\lib\windows\clang_rt.asan_dynamic-x86_64.dll+0x180041f77)
    #1 0x7ff627a3911d in __crt_stdio_output::output_processor<char,__crt_stdio_output::stream_output_adapter<char>,__crt_stdio_output::standard_base<char,__crt_stdio_output::stream_output_adapter<char> > >::type_case_s_compute_narrow_string_length C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio_output.h:2353
    #2 0x7ff627a3911d in __crt_stdio_output::output_processor<char, class __crt_stdio_output::stream_output_adapter<char>, class __crt_stdio_output::standard_base<char, class __crt_stdio_output::stream_output_adapter<char>>>::type_case_s(void) C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio_output.h:2340
    #3 0x7ff627a38b30 in __crt_stdio_output::output_processor<char, class __crt_stdio_output::stream_output_adapter<char>, class __crt_stdio_output::standard_base<char, class __crt_stdio_output::stream_output_adapter<char>>>::state_case_type(void) C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio_output.h:2066
    #4 0x7ff627a38170 in __crt_stdio_output::output_processor<char, class __crt_stdio_output::stream_output_adapter<char>, class __crt_stdio_output::standard_base<char, class __crt_stdio_output::stream_output_adapter<char>>>::process(void) C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio_output.h:1704
    #5 0x7ff627a397e1 in <lambda_303760bc4008a2b3ec4768a30b06a80c>::operator() C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\src\appcrt\stdio\output.cpp:48
    #6 0x7ff627a505a9 in __crt_seh_guarded_call<int>::operator()<<lambda_d854c62834386a3b23916ad6dae2782d>,<lambda_303760bc4008a2b3ec4768a30b06a80c> &,<lambda_4780a7ea4f8cbd2590aec34bd14e2bbf> > C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\VCCRT\vcruntime\inc\internal_shared.h:204
    #7 0x7ff627a35d2d in __acrt_lock_stream_and_call C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio.h:297
    #8 0x7ff627a35d2d in common_vfprintf C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\src\appcrt\stdio\output.cpp:37
    #9 0x7ff627a35d2d in __stdio_common_vfprintf C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\src\appcrt\stdio\output.cpp:61
    #10 0x7ff627a3305d in _vfprintf_l C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt\stdio.h:645
    #11 0x7ff627a32e2f in printf C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt\stdio.h:960
    #12 0x7ff627a329a7 in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c:10
    #13 0x7ff627a3334f in invoke_main D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:78
    #14 0x7ff627a3334f in __scrt_common_main_seh D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:288
    #15 0x7ffd923fe956  (C:\WINDOWS\System32\KERNEL32.DLL+0x18002e956)
    #16 0x7ffd93967c1b  (C:\WINDOWS\SYSTEM32\ntdll.dll+0x180087c1b)

0x1184e7ea0130 is located 0 bytes inside of 16-byte region [0x1184e7ea0130,0x1184e7ea0140)
freed by thread T0 here:
    #0 0x7ffc861ac81f  (C:\Program Files\LLVM\lib\clang\22\lib\windows\clang_rt.asan_dynamic-x86_64.dll+0x18004c81f)
    #1 0x7ff627a32433 in free S:\compiler-rt\lib\asan\asan_malloc_win_thunk.cpp:52
    #2 0x7ff627a32997 in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c:9
    #3 0x7ff627a3334f in invoke_main D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:78
    #4 0x7ff627a3334f in __scrt_common_main_seh D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:288
    #5 0x7ffd923fe956  (C:\WINDOWS\System32\KERNEL32.DLL+0x18002e956)
    #6 0x7ffd93967c1b  (C:\WINDOWS\SYSTEM32\ntdll.dll+0x180087c1b)

previously allocated by thread T0 here:
    #0 0x7ffc861ac92f  (C:\Program Files\LLVM\lib\clang\22\lib\windows\clang_rt.asan_dynamic-x86_64.dll+0x18004c92f)
    #1 0x7ff627a32493 in malloc S:\compiler-rt\lib\asan\asan_malloc_win_thunk.cpp:64
    #2 0x7ff627a3297a in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\use_after_free.c:6
    #3 0x7ff627a3334f in invoke_main D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:78
    #4 0x7ff627a3334f in __scrt_common_main_seh D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:288
    #5 0x7ffd923fe956  (C:\WINDOWS\System32\KERNEL32.DLL+0x18002e956)
    #6 0x7ffd93967c1b  (C:\WINDOWS\SYSTEM32\ntdll.dll+0x180087c1b)

SUMMARY: AddressSanitizer: heap-use-after-free C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\minkernel\crts\ucrt\inc\corecrt_internal_stdio_output.h:2353 in __crt_stdio_output::output_processor<char,__crt_stdio_output::stream_output_adapter<char>,__crt_stdio_output::standard_base<char,__crt_stdio_output::stream_output_adapter<char> > >::type_case_s_compute_narrow_string_length
Shadow bytes around the buggy address:
  0x1184e7e9fe80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x1184e7e9ff00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x1184e7e9ff80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x1184e7ea0000: fa fa 00 06 fa fa 00 05 fa fa 06 fa fa fa 00 06
  0x1184e7ea0080: fa fa 00 07 fa fa 00 07 fa fa 00 06 fa fa 00 07
=>0x1184e7ea0100: fa fa 00 07 fa fa[fd]fd fa fa fa fa fa fa fa fa
  0x1184e7ea0180: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x1184e7ea0200: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x1184e7ea0280: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x1184e7ea0300: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
  0x1184e7ea0380: fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa fa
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
==5088==ABORTING
```

## After: Patched Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\use_after_free_patched.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\use_after_free_patched_asan.exe
exit code: 0
(no output)

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\use_after_free_patched_asan.exe
exit code: 0
message: ECE 202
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
