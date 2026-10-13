# Super Pickle organizer solution

## Quick payload check

Open `http://127.0.0.1:3001`, paste the following value into the payload field,
and submit it:

```text
gARWYnVpbFx1MDA3NGlucwpWZXZcdTAwNjFsCpNWX19pbXBcdTAwNmZydF9fKCdvXHUwMDczJykuZW52aXJvblsnRkxcdTAwNDFHJ10KhVIu
```

The response should contain the deployed flag. The same check can be performed
automatically with:

```sh
python solve.py http://127.0.0.1:3001
```

## Why the payload works

The application Base64-decodes the submission, searches the resulting bytes
for a denylist, and then passes those same bytes to `pickle.load`.

The filter and the unpickler interpret strings differently. Protocol-0
`UNICODE` opcodes accept `raw-unicode-escape` sequences. The filter therefore
sees text such as `ev\\u0061l`, while the pickle virtual machine resolves it as
`eval`.

The payload:

1. Pushes escaped versions of `builtins` and `eval`.
2. Uses `STACK_GLOBAL` to resolve `builtins.eval`.
3. Pushes `__import__('os').environ['FLAG']` with letters in blocked words
   represented as Unicode escapes.
4. Uses `TUPLE1` and `REDUCE` to evaluate that expression.
5. Returns the flag through the normal result area.

The flag is supplied through Docker's required `FLAG` environment variable.
