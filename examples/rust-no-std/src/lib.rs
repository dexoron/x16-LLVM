#![no_std]
use core::panic::PanicInfo;
extern "C" {
    fn pros_rust_exit(status: i32) -> !;
    fn pros_rust_write_text(text: *const u8, len: u32) -> i32;
    fn pros_rust_call_i32(callback: extern "C" fn(i32)->i32, value: i32) -> i32;
}
#[panic_handler]
fn panic(_: &PanicInfo) -> ! { unsafe { pros_rust_exit(70) } }
#[no_mangle]
pub extern "C" fn rust_add(x: i32, y: i32) -> i32 { x.wrapping_mul(3).wrapping_add(y) }
#[repr(C)]
pub struct Triple { a: i32, b: i32, c: i32 }
#[no_mangle]
pub extern "C" fn rust_transform(v: Triple) -> Triple {
    Triple { a: v.a + 4, b: v.b - 4, c: v.c * 2 }
}
#[no_mangle]
pub unsafe extern "C" fn rust_slice_sum(p: *const u8, n: usize) -> u32 {
    core::slice::from_raw_parts(p,n).iter().fold(0u32, |s,&x| s.wrapping_add(x as u32))
}
#[no_mangle]
pub extern "C" fn rust_check_callback(callback: extern "C" fn(i32)->i32) -> i32 { unsafe { pros_rust_call_i32(callback,7) } }
#[no_mangle]
pub extern "C" fn rust_panic() -> ! { panic!("test panic") }
#[no_mangle]
pub extern "C" fn rust_message() -> i32 {
    let message = b"Rust core OK\r\n";
    unsafe { pros_rust_write_text(message.as_ptr(), message.len() as u32) }
}
#[no_mangle]
pub unsafe extern "C" fn rust_copy(dst: *mut u8, src: *const u8, n: usize) -> usize {
    core::ptr::copy_nonoverlapping(src,dst,n);
    n
}
