//! Switches the trackball mode with the active layer:
//! layer 4 = scroll, layer 5 = sniper (indexes as in keyboard.toml), everything else = cursor.

use rmk::event::{LayerChangeEvent, PointingProcessorEvent, publish_event};
use rmk::input_device::pointing::{CursorConfig, PointingMode, ScrollConfig, SniperConfig};
use rmk::macros::processor;

const SCROLL_LAYER: u8 = 4;
const SNIPER_LAYER: u8 = 5;

#[processor(subscribe = [LayerChangeEvent])]
pub struct PointingModes;

impl PointingModes {
    async fn on_layer_change_event(&mut self, LayerChangeEvent(layer): LayerChangeEvent) {
        let mode = match layer {
            SCROLL_LAYER => PointingMode::Scroll(ScrollConfig {
                multiplier_x: 1,
                divisor_x: 10,
                multiplier_y: 1,
                divisor_y: 10,
                invert_x: false,
                invert_y: false,
            }),
            SNIPER_LAYER => PointingMode::Sniper(SniperConfig {
                multiplier: 1,
                divisor: 2,
                invert_x: false,
                invert_y: false,
            }),
            _ => PointingMode::Cursor(CursorConfig::default()),
        };
        publish_event(PointingProcessorEvent { device_id: 255, mode });
    }
}
