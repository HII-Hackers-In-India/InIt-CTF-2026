Name: Two Layers Category: Crypto Difficulty: Easy Points: 100 Flag type: Static, case-sensitive Flag: init{r0t_th3n_b64_1s_n0t_s3cur1ty}

Description: We intercepted this string from a careless admin. He swore he'd "double-encoded it for safety." Prove him wrong.

dmF2Z3tlMGdfZ3UzYV9vNjRfMWZfYTBnX2YzcGhlMWdsfQ==

Flag format: init{...}

Hints:

The == at the end of a string means something. Look up where you usually see it.
Once you decode the first layer, the result still looks like a flag but the letters are shifted.
The second layer is one of the oldest ciphers there is. It shifts every letter by the same fixed amount, and applying it twice gets you back to where you started.

solution:

Base64-decode the string: vaqg{e0g_...}
ROT13 the result: init{r0t_th3n_b64_1s_n0t_s3cur1ty}
