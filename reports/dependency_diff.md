# Dependency Version Diff

## Summary Table
| Package | Old | New | Status |
|---|---|---|---|
| requests | 2.31.0 | 2.32.5 | updated |
| urllib3 | 2.0.7 | 2.5.0 | updated |
| idna | 3.4 | 3.11 | updated |
| charset-normalizer | 3.1.0 | 3.4.4 | updated |
| certifi | 2023.7.22 | 2025.11.12 | updated |
| click | 8.1.7 | 8.3.1 | updated |
| rich | 13.7.0 | 14.2.0 | updated |
| typer | 0.12.3 | 0.20.0 | updated |
| packaging | 23.2 | 25.0 | updated |
| httpx | 0.24.1 | 0.28.1 | updated |
| tqdm | 4.65.0 | 4.67.1 | updated |
| toml | 0.10.2 | 0.10.2 | unchanged |

## Unified Diff

````diff
  # Sample outdated requirements for testing (pure Python, 3.13 compatible)
- requests==2.31.0
?              ^ ^

+ requests==2.32.5
?              ^ ^

- urllib3==2.0.7
?             --

+ urllib3==2.5.0
?            ++

- idna==3.4
?         ^

+ idna==3.11
?         ^^

- charset-normalizer==3.1.0
?                       ^ ^

+ charset-normalizer==3.4.4
?                       ^ ^

- certifi==2023.7.22
?             ^ ^  -

+ certifi==2025.11.12
?             ^ ^^ +

- click==8.1.7
?           --

+ click==8.3.1
?          ++

- rich==13.7.0
?        ^ ^

+ rich==14.2.0
?        ^ ^

- typer==0.12.3
?          -  ^

+ typer==0.20.0
?           + ^

- packaging==23.2
?             ^ ^

+ packaging==25.0
?             ^ ^

- httpx==0.24.1
?           ^

+ httpx==0.28.1
?           ^

- tqdm==4.65.0
?          ^ ^

+ tqdm==4.67.1
?          ^ ^

  toml==0.10.2
````
