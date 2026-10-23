Name: Le Chiffre Category: Crypto Difficulty: Easy-Medium, case-sensitive Flag: init{v1g3n3r3_w4s_n0t_th3_4nsw3r}

Description: A message was left on an old forum, along with a note: "The key is the hour when everything goes quiet."

uvlg{d1m3u3k3_i4a_q0g_bn3_4uli3z}

Flag format: init{...}

Hints:
Different letters get shifted by different amounts. Think of a famous Frenchman's cipher.
The flag format is init{. Compare it with uvlg{ and see how far each letter moved. The shifts spell out the start of the key.
The key is a single word, and it names a time of day. Once you have it, an online tool that supports keyed ciphers will do the rest.

solution:

Cipher: Vigenère. Key: midnight.
Known-plaintext check: init vs uvlg gives shifts 12, 8, 3, 13 = m, i, d, n.
Decrypt (digits and braces unchanged): init{v1g3n3r3_w4s_n0t_th3_4nsw3r}
