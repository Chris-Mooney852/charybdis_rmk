use std::fs;
use std::io::Read;
use std::path::PathBuf;

use const_gen::*;
use xz2::read::XzEncoder;

fn main() {
    println!("cargo:rerun-if-changed=keyboard.toml");
    println!("cargo:rerun-if-changed=vial.json");
    println!("cargo:rerun-if-changed=memory.x");

    let out = PathBuf::from(std::env::var_os("OUT_DIR").unwrap());

    // Embed the compressed vial.json so Vial can read the layout from the keyboard.
    let vial = json::stringify(json::parse(&fs::read_to_string("vial.json").unwrap()).unwrap());
    let mut compressed = Vec::new();
    XzEncoder::new(vial.as_bytes(), 6).read_to_end(&mut compressed).unwrap();
    let keyboard_id: Vec<u8> = vec![0xB9, 0xBC, 0x09, 0xB2, 0x9D, 0x37, 0x4C, 0xEA];
    let consts = [
        const_declaration!(pub VIAL_KEYBOARD_DEF = compressed),
        const_declaration!(pub VIAL_KEYBOARD_ID = keyboard_id),
    ]
    .map(|s| "#[allow(clippy::redundant_static_lifetimes)]\n".to_owned() + &s)
    .join("\n");
    fs::write(out.join("config_generated.rs"), consts).unwrap();

    // Linker setup.
    fs::copy("memory.x", out.join("memory.x")).unwrap();
    println!("cargo:rustc-link-search={}", out.display());
    println!("cargo:rustc-link-arg=--nmagic");
    println!("cargo:rustc-link-arg=-Tlink.x");
    println!("cargo:rustc-link-arg=-Tdefmt.x");
}
