Protect a message with a checksum (CRC-8), one byte per clock.

- The checksum of a message starts at 255. For each byte: XOR the byte into the checksum, then do this 8 times: if the top bit of the checksum is 1, shift left by one and XOR with 7 (00000111), otherwise just shift left by one. The checksum keeps 8 bits.
- At each rising clock edge where `valid` is 1, the byte on `data` is taken in, all 8 steps at once. When `valid` is 0, `data` is ignored.
- `start` 1 begins a new message at that edge: the old checksum is thrown away and 255 is used in its place. If `valid` is also 1, `data` is the first byte of the new message. If `valid` is 0, `crc` becomes 255.
- `crc` is the checksum so far. After reset it is 255.
- `ok` is 1 while `crc` is 0.
