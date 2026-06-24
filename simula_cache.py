import sys
import random

ESCRITA_THROUGH = 0
ESCRITA_BACK = 1


def eh_potencia_de_dois(valor):
    return valor > 0 and (valor & (valor - 1)) == 0


def ler_argumentos(argv):
    if len(argv) != 8:
        sys.exit("Erro: numero de argumentos invalido.")

    try:
        politica_escrita = int(argv[0])
        tamanho_linha = int(argv[1])
        num_linhas = int(argv[2])
        associatividade = int(argv[3])
        tempo_hit = float(argv[4])
        politica_substituicao = argv[5].upper()
        tempo_mp = float(argv[6])
        arquivo = argv[7]
    except ValueError:
        sys.exit("Erro: parametros numericos invalidos.")

    if politica_escrita not in (ESCRITA_THROUGH, ESCRITA_BACK):
        sys.exit("Erro: politica_escrita deve ser 0 (write-through) ou 1 (write-back).")
    if not eh_potencia_de_dois(tamanho_linha):
        sys.exit("Erro: tamanho_linha deve ser potencia de 2.")
    if not eh_potencia_de_dois(num_linhas):
        sys.exit("Erro: num_linhas deve ser potencia de 2.")
    if not eh_potencia_de_dois(associatividade):
        sys.exit("Erro: associatividade deve ser potencia de 2.")
    if associatividade < 1 or associatividade > num_linhas:
        sys.exit("Erro: associatividade deve satisfazer 1 <= associatividade <= num_linhas.")
    if politica_substituicao not in ("LRU", "RANDOM"):
        sys.exit("Erro: politica_substituicao deve ser LRU ou RANDOM.")
    if tempo_hit < 0 or tempo_mp < 0:
        sys.exit("Erro: tempo_hit e tempo_mp devem ser nao negativos.")

    return {
        "politica_escrita": politica_escrita,
        "tamanho_linha": tamanho_linha,
        "num_linhas": num_linhas,
        "associatividade": associatividade,
        "tempo_hit": tempo_hit,
        "politica_substituicao": politica_substituicao,
        "tempo_mp": tempo_mp,
        "arquivo": arquivo,
    }


def nova_linha():
    return {"tag": None, "valida": False, "dirty": False, "lru": 0}


def escolher_vitima(conjunto, politica_subs):
    for i, linha in enumerate(conjunto):
        if not linha["valida"]:
            return i
    if politica_subs == "LRU":
        return min(range(len(conjunto)), key=lambda i: conjunto[i]["lru"])
    return random.randrange(len(conjunto))


def imprimir_relatorio(cache, params):
    total_acessos = cache["total_leituras"] + cache["total_escritas"]
    total_hits = cache["hits_leitura"] + cache["hits_escrita"]
    taxa_leitura = cache["hits_leitura"] / cache["total_leituras"] if cache["total_leituras"] else 0.0
    taxa_escrita = cache["hits_escrita"] / cache["total_escritas"] if cache["total_escritas"] else 0.0
    taxa_global = total_hits / total_acessos if total_acessos else 0.0
    tempo_medio = cache["tempo_hit"] + (1.0 - taxa_global) * cache["tempo_mp"]
    nome_politica = (
        "Write-back (write-allocate)" if cache["politica_escrita"] == ESCRITA_BACK
        else "Write-through (write-non-allocate)"
    )

    print("=" * 60)
    print("RELATORIO DA SIMULACAO DE CACHE")
    print("=" * 60)
    print(f"Politica de escrita    : {nome_politica}")
    print(f"Tamanho da linha        : {params['tamanho_linha']}")
    print(f"Numero de linhas        : {params['num_linhas']}")
    print(f"Associatividade         : {params['associatividade']}")
    print(f"Numero de conjuntos     : {cache['num_conjuntos']}")
    print(f"Tempo de hit (ns)       : {params['tempo_hit']:.4f}")
    print(f"Politica de substituicao: {params['politica_substituicao']}")
    print(f"Tempo de memoria (ns)   : {params['tempo_mp']:.4f}")
    print(f"Arquivo de enderecos    : {params['arquivo']}")
    print()
    print(f"Total de leituras       : {cache['total_leituras']}")
    print(f"Total de escritas       : {cache['total_escritas']}")
    print(f"Total de acessos        : {total_acessos}")
    print()
    print(f"Leituras na memoria     : {cache['leituras_mp']}")
    print(f"Escritas na memoria     : {cache['escritas_mp']}")
    print()
    print(f"Taxa de hit leitura     : {taxa_leitura * 100:.4f}% ({cache['hits_leitura']}/{cache['total_leituras']})")
    print(f"Taxa de hit escrita     : {taxa_escrita * 100:.4f}% ({cache['hits_escrita']}/{cache['total_escritas']})")
    print(f"Taxa de hit global      : {taxa_global * 100:.4f}% ({total_hits}/{total_acessos})")
    print()
    print(f"Tempo medio de acesso   : {tempo_medio:.4f} ns")
    print("=" * 60)


def executar(params):
    num_conjuntos = params["num_linhas"] // params["associatividade"]
    bits_offset = params["tamanho_linha"].bit_length() - 1
    bits_index = num_conjuntos.bit_length() - 1
    index_mask = (1 << bits_index) - 1
    offset_mask = (1 << bits_offset) - 1

    cache = {
        "num_conjuntos": num_conjuntos,
        "bits_offset": bits_offset,
        "bits_index": bits_index,
        "politica_escrita": params["politica_escrita"],
        "politica_substituicao": params["politica_substituicao"],
        "tempo_hit": params["tempo_hit"],
        "tempo_mp": params["tempo_mp"],
        "conjuntos": [[nova_linha() for _ in range(params["associatividade"])] for _ in range(num_conjuntos)],
        "memoria_principal": {},
        "relogio": 0,
        "total_leituras": 0, "total_escritas": 0,
        "hits_leitura": 0, "hits_escrita": 0,
        "leituras_mp": 0, "escritas_mp": 0,
    }

    with open(params["arquivo"], "r", encoding="utf-8") as arquivo:
        for numero_linha, linha_bruta in enumerate(arquivo, start=1):
            linha = linha_bruta.strip()
            if not linha:
                continue

            tokens = linha.split()
            if len(tokens) < 2:
                sys.exit(f"Erro: linha {numero_linha} mal formada: '{linha}'")

            endereco_hex, operacao = tokens[-2], tokens[-1].upper()
            try:
                endereco = int(endereco_hex, 16)
            except ValueError:
                sys.exit(f"Erro: linha {numero_linha} mal formada: '{linha}'")
            if operacao not in ("R", "W"):
                sys.exit(f"Erro: operacao invalida '{operacao}' na linha {numero_linha}")

            cache["relogio"] += 1
            index = (endereco >> bits_offset) & index_mask
            tag = endereco >> (bits_offset + bits_index)
            endereco_bloco = endereco & ~offset_mask
            conjunto = cache["conjuntos"][index]

            hit = False
            for linha_cache in conjunto:
                if linha_cache["valida"] and linha_cache["tag"] == tag:
                    linha_cache["lru"] = cache["relogio"]
                    hit = True
                    if operacao == "R":
                        cache["total_leituras"] += 1
                        cache["hits_leitura"] += 1
                    else:
                        cache["total_escritas"] += 1
                        cache["hits_escrita"] += 1
                        if cache["politica_escrita"] == ESCRITA_BACK:
                            linha_cache["dirty"] = True
                        else:
                            cache["escritas_mp"] += 1
                            cache["memoria_principal"][endereco_bloco] = 1
                    break

            if not hit:
                if operacao == "R":
                    cache["total_leituras"] += 1
                    cache["leituras_mp"] += 1
                    cache["memoria_principal"].get(endereco_bloco, 0)
                    pos = escolher_vitima(conjunto, cache["politica_substituicao"])
                    vitima = conjunto[pos]
                    if vitima["valida"] and vitima["dirty"]:
                        cache["escritas_mp"] += 1
                    conjunto[pos] = {"tag": tag, "valida": True, "dirty": False, "lru": cache["relogio"]}
                else:
                    cache["total_escritas"] += 1
                    if cache["politica_escrita"] == ESCRITA_THROUGH:
                        cache["escritas_mp"] += 1
                        cache["memoria_principal"][endereco_bloco] = 1
                    else:
                        cache["leituras_mp"] += 1
                        cache["memoria_principal"].get(endereco_bloco, 0)
                        pos = escolher_vitima(conjunto, cache["politica_substituicao"])
                        vitima = conjunto[pos]
                        if vitima["valida"] and vitima["dirty"]:
                            cache["escritas_mp"] += 1
                        conjunto[pos] = {"tag": tag, "valida": True, "dirty": True, "lru": cache["relogio"]}

    if cache["politica_escrita"] == ESCRITA_BACK:
        for index, conjunto in enumerate(cache["conjuntos"]):
            for linha_cache in conjunto:
                if linha_cache["valida"] and linha_cache["dirty"]:
                    cache["escritas_mp"] += 1
                    linha_cache["dirty"] = False

    imprimir_relatorio(cache, params)


def main():
    params = ler_argumentos(sys.argv[1:])
    executar(params)


if __name__ == "__main__":
    main()
