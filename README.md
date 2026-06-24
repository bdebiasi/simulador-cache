# Simulador de Memória Cache

Simulador de cache associativa por conjuntos desenvolvido em Python. Aceita arquivos de trace com endereços de 32 bits e suporta políticas de escrita write-through e write-back, com substituição LRU ou RANDOM.

## Como usar

Para chamar o simulador, rode o comando:

```
py simula_cache.py <politica_escrita> <tamanho_linha> <num_linhas> <associatividade> <tempo_hit> <politica_subst> <tempo_mp> <arquivo_trace>
```

Por exemplo, para simular uma cache de 16 KB com blocos de 128 bytes, 4 vias, LRU e write-back:

```
py simula_cache.py 1 128 1024 4 4 LRU 60 oficial.cache
```

Os arquivos de trace disponíveis são `oficial.cache` e `teste.cache`.

## Parâmetros

| # | Parâmetro | Descrição |
|---|-----------|-----------|
| 1 | `politica_escrita` | `0` = Write-through (write-non-allocate) · `1` = Write-back (write-allocate) |
| 2 | `tamanho_linha` | Tamanho do bloco em bytes — deve ser potência de 2 (ex: `8`, `16`, `64`, `128`) |
| 3 | `num_linhas` | Número total de linhas da cache — deve ser potência de 2 (ex: `64`, `256`, `1024`) |
| 4 | `associatividade` | Vias por conjunto — potência de 2 e ≤ `num_linhas`. Use `1` para mapeamento direto e o mesmo valor de `num_linhas` para totalmente associativo |
| 5 | `tempo_hit` | Tempo de acesso à cache em nanossegundos (ex: `4`) |
| 6 | `politica_subst` | Política de substituição: `LRU` ou `RANDOM` |
| 7 | `tempo_mp` | Tempo de acesso à memória principal em nanossegundos (ex: `60`) |
| 8 | `arquivo_trace` | Arquivo de trace a usar: `oficial.cache` ou `teste.cache`. Cada linha deve ter um endereço hexadecimal e a operação (`R` ou `W`) |
