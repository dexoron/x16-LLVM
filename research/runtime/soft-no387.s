	.att_syntax
	.code16
	.file	"soft.c"
	.text
	.globl	add                             # -- Begin function add
	.prefalign	4, .Lfunc_end0, nop
	.type	add,@function
add:                                    # @add
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	12(%ebp)
	pushl	8(%ebp)
	calll	__addsf3
	addl	$8, %esp
	popl	%ebp
	retl
.Lfunc_end0:
	.size	add, .Lfunc_end0-add
                                        # -- End function
	.globl	divd                            # -- Begin function divd
	.prefalign	4, .Lfunc_end1, nop
	.type	divd,@function
divd:                                   # @divd
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	20(%ebp)
	pushl	16(%ebp)
	pushl	12(%ebp)
	pushl	8(%ebp)
	calll	__divdf3
	addl	$16, %esp
	popl	%ebp
	retl
.Lfunc_end1:
	.size	divd, .Lfunc_end1-divd
                                        # -- End function
	.globl	div64                           # -- Begin function div64
	.prefalign	4, .Lfunc_end2, nop
	.type	div64,@function
div64:                                  # @div64
# %bb.0:
	pushl	%ebp
	movl	%esp, %ebp
	pushl	20(%ebp)
	pushl	16(%ebp)
	pushl	12(%ebp)
	pushl	8(%ebp)
	calll	__divdi3
	addl	$16, %esp
	popl	%ebp
	retl
.Lfunc_end2:
	.size	div64, .Lfunc_end2-div64
                                        # -- End function
	.ident	"clang version 23.1.5"
	.section	".note.GNU-stack","",@progbits
	.addrsig
