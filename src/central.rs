#![no_main]
#![no_std]

mod pointing;

use rmk::macros::rmk_central;

#[rmk_central]
mod keyboard_central {
    #[register_processor(event)]
    fn pointing_modes() -> crate::pointing::PointingModes {
        crate::pointing::PointingModes
    }
}
