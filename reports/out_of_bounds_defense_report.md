# Agentic AI Memory Safety Defense Report

Input source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c`
Patched source: `C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\out_of_bounds_patched.c`

## Executive Summary

The defense pipeline found 1 likely memory-safety issue(s).
Before verification: ==37792==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x00f00672f66c at pc 0x7ff793722a8f bp 0x00f00672f5c0 sp 0x00f00672f608
After verification: AddressSanitizer did not report a memory error.

## Findings

### Finding 1: out-of-bounds array write

- Source line: 6
- Evidence: scores[3] writes past an array declared with 3 elements.
- Why dangerous: Out-of-bounds writes corrupt neighboring stack or heap data and can become exploitable memory corruption.
- Course connection: As mentioned in the lecture, out-of-bounds writes are among the most dangerous software weaknesses.
- Patch strategy: Change the write to an in-bounds index or add an index check.

## Before: ASan Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\out_of_bounds_asan.exe
exit code: 0
C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c:6:5: warning: array index 3 is past the end of the array (that has type 'int[3]') [-Warray-bounds]
    6 |     scores[3] = 100;
      |     ^      ~
C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c:4:5: note: array 'scores' declared here
    4 |     int scores[3] = {90, 91, 92};
      |     ^
1 warning generated.

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\out_of_bounds_asan.exe
exit code: 1
=================================================================
==37792==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x00f00672f66c at pc 0x7ff793722a8f bp 0x00f00672f5c0 sp 0x00f00672f608
WRITE of size 4 at 0x00f00672f66c thread T0
    #0 0x7ff793722a8e in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c:6
    #1 0x7ff7937234af in invoke_main D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:78
    #2 0x7ff7937234af in __scrt_common_main_seh D:\a\_work\1\s\src\vctools\crt\vcstartup\src\startup\exe_common.inl:288
    #3 0x7ffd923fe956  (C:\WINDOWS\System32\KERNEL32.DLL+0x18002e956)
    #4 0x7ffd93967c1b  (C:\WINDOWS\SYSTEM32\ntdll.dll+0x180087c1b)

Address 0x00f00672f66c is located in stack of thread T0 at offset 44 in frame
    #0 0x7ff79372296f in main C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c:3

  This frame has 1 object(s):
    [32, 44) 'scores' (line 4) <== Memory access at offset 44 overflows this variable
HINT: this may be a false positive if your program uses some custom stack unwind mechanism, swapcontext or vfork
      (longjmp, SEH and C++ exceptions *are* supported)
SUMMARY: AddressSanitizer: stack-buffer-overflow C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\examples\out_of_bounds.c:6 in main
Shadow bytes around the buggy address:
  0x00f00672f380: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f400: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f480: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f500: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f580: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
=>0x00f00672f600: 00 00 00 00 00 00 00 00 f1 f1 f1 f1 00[04]f3 f3
  0x00f00672f680: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f700: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f780: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f800: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x00f00672f880: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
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
==37792==ABORTING
```

## After: Patched Build And Run

```text
$ clang -fsanitize=address -fno-omit-frame-pointer -g -O0 C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\reports\out_of_bounds_patched.c -o C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\out_of_bounds_patched_asan.exe
exit code: 0
(no output)

$ C:\Users\marci\Desktop\ECE 202\Final Project\ECE202_Memory_Defense_Assistant\build\out_of_bounds_patched_asan.exe
exit code: 0
last score: 100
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
