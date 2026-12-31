#![no_std]
use core::panic::PanicInfo;
#[panic_handler] fn panic(_: &PanicInfo) -> ! { loop {} }
#[no_mangle] pub extern "C" fn rust_add(x: i32, y: i32) -> i32 { x * 3 + y }
#[no_mangle]
pub unsafe extern "C" fn rust_slice_sum(p: *const u8, len: usize) -> u32 {
    let slice = core::slice::from_raw_parts(p, len);
    slice.iter().fold(0u32, |sum, &x| sum.wrapping_add(x as u32))
}
