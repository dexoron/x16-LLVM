; ModuleID = 'research/abi/aggregate.c'
source_filename = "research/abi/aggregate.c"
target datalayout = "e-m:e-p:32:32-p270:32:32-p271:32:32-p272:64:64-i128:128-f64:32:64-f80:32-n8:16:32-S128"
target triple = "i386-unknown-none-code16"

%struct.triple = type { i32, i32, i32 }

; Function Attrs: noinline nounwind optnone
define dso_local void @transform(ptr dead_on_unwind noalias writable sret(%struct.triple) align 4 %0, i32 %1, i32 %2, i32 %3, i32 noundef %4) #0 {
  %6 = alloca ptr, align 4
  %7 = alloca %struct.triple, align 4
  %8 = alloca i32, align 4
  store ptr %0, ptr %6, align 4
  %9 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 0
  store i32 %1, ptr %9, align 4
  %10 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 1
  store i32 %2, ptr %10, align 4
  %11 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 2
  store i32 %3, ptr %11, align 4
  store i32 %4, ptr %8, align 4
  %12 = getelementptr inbounds nuw %struct.triple, ptr %0, i32 0, i32 0
  %13 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 0
  %14 = load i32, ptr %13, align 4
  %15 = load i32, ptr %8, align 4
  %16 = add nsw i32 %14, %15
  store i32 %16, ptr %12, align 4
  %17 = getelementptr inbounds nuw %struct.triple, ptr %0, i32 0, i32 1
  %18 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 1
  %19 = load i32, ptr %18, align 4
  %20 = load i32, ptr %8, align 4
  %21 = sub nsw i32 %19, %20
  store i32 %21, ptr %17, align 4
  %22 = getelementptr inbounds nuw %struct.triple, ptr %0, i32 0, i32 2
  %23 = getelementptr inbounds nuw %struct.triple, ptr %7, i32 0, i32 2
  %24 = load i32, ptr %23, align 4
  %25 = mul nsw i32 %24, 2
  store i32 %25, ptr %22, align 4
  ret void
}

; Function Attrs: noinline nounwind optnone
define dso_local i32 @varsum(i32 noundef %0, ...) #0 {
  %2 = alloca i32, align 4
  %3 = alloca ptr, align 4
  %4 = alloca i32, align 4
  %5 = alloca i32, align 4
  store i32 %0, ptr %2, align 4
  call void @llvm.va_start.p0(ptr %3)
  store i32 0, ptr %4, align 4
  store i32 0, ptr %5, align 4
  br label %6

6:                                                ; preds = %16, %1
  %7 = load i32, ptr %5, align 4
  %8 = load i32, ptr %2, align 4
  %9 = icmp slt i32 %7, %8
  br i1 %9, label %10, label %19

10:                                               ; preds = %6
  %11 = load ptr, ptr %3, align 4
  %12 = getelementptr inbounds i8, ptr %11, i32 4
  store ptr %12, ptr %3, align 4
  %13 = load i32, ptr %11, align 4
  %14 = load i32, ptr %4, align 4
  %15 = add nsw i32 %14, %13
  store i32 %15, ptr %4, align 4
  br label %16

16:                                               ; preds = %10
  %17 = load i32, ptr %5, align 4
  %18 = add nsw i32 %17, 1
  store i32 %18, ptr %5, align 4
  br label %6, !llvm.loop !3

19:                                               ; preds = %6
  call void @llvm.va_end.p0(ptr %3)
  %20 = load i32, ptr %4, align 4
  ret i32 %20
}

; Function Attrs: nocallback nofree nosync nounwind willreturn
declare void @llvm.va_start.p0(ptr) #1

; Function Attrs: nocallback nofree nosync nounwind willreturn
declare void @llvm.va_end.p0(ptr) #1

attributes #0 = { noinline nounwind optnone "frame-pointer"="all" "min-legal-vector-width"="0" "no-builtins" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="i386" "target-features"="+x87" }
attributes #1 = { nocallback nofree nosync nounwind willreturn }

!llvm.module.flags = !{!0, !1}
!llvm.ident = !{!2}

!0 = !{i32 1, !"NumRegisterParameters", i32 0}
!1 = !{i32 7, !"frame-pointer", i32 2}
!2 = !{!"clang version 23.1.5"}
!3 = distinct !{!3, !4}
!4 = !{!"llvm.loop.mustprogress"}
