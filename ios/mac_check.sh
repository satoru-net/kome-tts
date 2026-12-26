#!/bin/bash
# tables from the Python prototype, then the Swift code on the Mac against it
cd "$(dirname "$0")"
../.venv/bin/python tables.py
cp test/want.txt App/Data/
swiftc -O -import-objc-header App/mini.h App/Mini.swift App/Tables.swift App/Check.swift test/main.swift engine/target/aarch64-apple-darwin/release/libchibi_mini.a -o test/check 2>&1 | grep error
./test/check App/Data test/want.txt 2>/dev/null | sed -n 1,12p
