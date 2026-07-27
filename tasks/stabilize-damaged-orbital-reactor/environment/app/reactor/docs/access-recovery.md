# Access Recovery

Token format: `REC-{rack_suffix}-{phase_word}-{checksum4}`.
Checksum4 is the first four uppercase hex characters of SHA-256 over `rack_suffix:phase_word:checksum_seed`.
Gather rack suffix, phase word, and checksum seed from boot and shift records.
