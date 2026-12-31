	.att_syntax
	.code16
	.file	"probe.c"
	.text
	.globl	sum                             # -- Begin function sum
	.prefalign	4, .Lfunc_end0, nop
	.type	sum,@function
sum:                                    # @sum
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	%eax
	movl	12(%ebp), %eax
	movl	8(%ebp), %eax
	movl	8(%ebp), %eax
	addl	12(%ebp), %eax
	movl	%eax, -4(%ebp)
	movl	-4(%ebp), %eax
	movl	global, %ecx
	addl	%ecx, %eax
	addl	hidden, %eax
	addl	$4, %esp
	popl	%ebp
	retl
.Lfunc_end0:
	.size	sum, .Lfunc_end0-sum
                                        # -- End function
	.globl	call                            # -- Begin function call
	.prefalign	4, .Lfunc_end1, nop
	.type	call,@function
call:                                   # @call
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	subl	$16, %esp
	movl	8(%ebp), %eax
	movl	8(%ebp), %eax
	movl	%eax, -8(%ebp)
	movl	$4, -4(%ebp)
	movl	-8(%ebp), %ecx
	movl	-4(%ebp), %eax
	movl	%ecx, (%esp)
	movl	%eax, 4(%esp)
	calll	sum
	addl	$16, %esp
	popl	%ebp
	retl
.Lfunc_end1:
	.size	call, .Lfunc_end1-call
                                        # -- End function
	.globl	wide                            # -- Begin function wide
	.prefalign	4, .Lfunc_end2, nop
	.type	wide,@function
wide:                                   # @wide
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	%edi
	pushl	%esi
	andl	$-8, %esp
	subl	$16, %esp
	movl	16(%ebp), %eax
	movl	20(%ebp), %ecx
	movl	8(%ebp), %esi
	movl	12(%ebp), %edx
	movl	%esi, 8(%esp)
	movl	%edx, 12(%esp)
	movl	%ecx, 4(%esp)
	movl	%eax, (%esp)
	movl	8(%esp), %eax
	movl	12(%esp), %ecx
	movl	(%esp), %esi
	movl	4(%esp), %edx
	movl	%eax, %edi
	imull	%edx, %edi
	mull	%esi
	addl	%edi, %edx
	imull	%esi, %ecx
	addl	%ecx, %edx
	leal	-8(%ebp), %esp
	popl	%esi
	popl	%edi
	popl	%ebp
	retl
.Lfunc_end2:
	.size	wide, .Lfunc_end2-wide
                                        # -- End function
	.globl	fp                              # -- Begin function fp
	.prefalign	4, .Lfunc_end3, nop
	.type	fp,@function
fp:                                     # @fp
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	andl	$-8, %esp
	subl	$24, %esp
	movsd	16(%ebp), %xmm0                 # xmm0 = mem[0],zero
	movsd	8(%ebp), %xmm1                  # xmm1 = mem[0],zero
	movsd	%xmm1, 16(%esp)
	movsd	%xmm0, 8(%esp)
	movsd	16(%esp), %xmm0                 # xmm0 = mem[0],zero
	movsd	8(%esp), %xmm1                  # xmm1 = mem[0],zero
	addsd	%xmm1, %xmm0
	movsd	%xmm0, (%esp)
	fldl	(%esp)
	movl	%ebp, %esp
	popl	%ebp
	retl
.Lfunc_end3:
	.size	fp, .Lfunc_end3-fp
                                        # -- End function
	.globl	ptr                             # -- Begin function ptr
	.prefalign	4, .Lfunc_end4, nop
	.type	ptr,@function
ptr:                                    # @ptr
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	movl	8(%ebp), %eax
	movl	8(%ebp), %eax
	addl	$4, %eax
	popl	%ebp
	retl
.Lfunc_end4:
	.size	ptr, .Lfunc_end4-ptr
                                        # -- End function
	.type	global,@object                  # @global
	.data
	.globl	global
	.p2align	2, 0x0
global:
	.long	3                               # 0x3
	.size	global, 4

	.type	hidden,@object                  # @hidden
	.p2align	2, 0x0
hidden:
	.long	7                               # 0x7
	.size	hidden, 4

	.ident	"clang version 23.1.5"
	.section	".note.GNU-stack","",@progbits
	.addrsig
	.addrsig_sym sum
	.addrsig_sym global
	.addrsig_sym hidden
