# Super Blind  organizer solution

The search form calls `/search?q=`. A normal search returns a record name
and description, but the `secret` column is never rendered. The input filter
rejects common words such as `select`, `union`, `or`, and `and`, the `CASE`
control words, dangerous timing/metadata functions, NUL bytes, SQL comments,
and semicolons.

The query is still assembled as:

```sql
SELECT name, description FROM records
WHERE name LIKE '%<input>%' ORDER BY name
```

SQLite's string concatenation and `iif` scalar function avoid the filtered
control words. The application registers `wait`, which sleeps briefly and
returns the same harmless value every time. This expression delays only when
the condition is true:

```text
' || iif((name='archive')*(substr(secret,1,1)='I'), wait(1), 'never') || '
```

Both branches return no visible records, so the oracle is response time. First
test `length(secret)=N`, then test each position with
`substr(secret,position,1)='candidate'`. `solve.py` measures the delay and
automates this process against the Docker service.
