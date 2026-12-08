class SHA256:
    """Implementação didática do algoritmo de hash SHA-256."""

    _INICIAIS = (
        0x6A09E667,
        0xBB67AE85,
        0x3C6EF372,
        0xA54FF53A,
        0x510E527F,
        0x9B05688C,
        0x1F83D9AB,
        0x5BE0CD19,
    )

    _CONSTANTES = (
        0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5,
        0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
        0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3,
        0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
        0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC,
        0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
        0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7,
        0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
        0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13,
        0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
        0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3,
        0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
        0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5,
        0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
        0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208,
        0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
    )
    _MASCARA = 0xFFFFFFFF

    @staticmethod
    def _rotacionar_direita(valor: int, quantidade: int) -> int:
        return ((valor >> quantidade) | (valor << (32 - quantidade))) & 0xFFFFFFFF

    def calcular_com_etapas(self, mensagem: str) -> tuple[str, dict[str, int]]:
        dados = mensagem.encode("utf-8")
        tamanho_original_bits = len(dados) * 8
        preenchimento = b"\x80"
        preenchimento += b"\x00" * ((56 - (len(dados) + 1) % 64) % 64)
        preenchimento += tamanho_original_bits.to_bytes(8, "big")
        dados_preenchidos = dados + preenchimento
        quantidade_blocos = len(dados_preenchidos) // 64
        iteracoes_expansao = 0
        iteracoes_rodadas = 0

        estado = list(self._INICIAIS)
        for inicio in range(0, len(dados_preenchidos), 64):
            bloco = dados_preenchidos[inicio:inicio + 64]
            palavras = [
                int.from_bytes(bloco[posicao:posicao + 4], "big")
                for posicao in range(0, 64, 4)
            ]

            for indice in range(16, 64):
                iteracoes_expansao += 1
                s0 = (
                    self._rotacionar_direita(palavras[indice - 15], 7)
                    ^ self._rotacionar_direita(palavras[indice - 15], 18)
                    ^ (palavras[indice - 15] >> 3)
                )
                s1 = (
                    self._rotacionar_direita(palavras[indice - 2], 17)
                    ^ self._rotacionar_direita(palavras[indice - 2], 19)
                    ^ (palavras[indice - 2] >> 10)
                )
                palavras.append(
                    (palavras[indice - 16] + s0 + palavras[indice - 7] + s1)
                    & self._MASCARA
                )

            a, b, c, d, e, f, g, h = estado
            for indice in range(64):
                iteracoes_rodadas += 1
                soma1 = (
                    self._rotacionar_direita(e, 6)
                    ^ self._rotacionar_direita(e, 11)
                    ^ self._rotacionar_direita(e, 25)
                )
                escolha = (e & f) ^ (~e & g)
                t1 = (
                    h + soma1 + escolha + self._CONSTANTES[indice] + palavras[indice]
                ) & self._MASCARA
                soma0 = (
                    self._rotacionar_direita(a, 2)
                    ^ self._rotacionar_direita(a, 13)
                    ^ self._rotacionar_direita(a, 22)
                )
                maioria = (a & b) ^ (a & c) ^ (b & c)
                t2 = (soma0 + maioria) & self._MASCARA

                h, g, f, e = g, f, e, (d + t1) & self._MASCARA
                d, c, b, a = c, b, a, (t1 + t2) & self._MASCARA

            estado = [
                (anterior + atual) & self._MASCARA
                for anterior, atual in zip(estado, (a, b, c, d, e, f, g, h))
            ]

        resultado = "".join(f"{palavra:08x}" for palavra in estado)
        etapas = {
            "bytes_entrada": len(dados),
            "bits_entrada": tamanho_original_bits,
            "bytes_preenchimento": len(preenchimento),
            "blocos": quantidade_blocos,
            "rodadas_por_bloco": 64,
            "iteracoes_expansao": iteracoes_expansao,
            "iteracoes_rodadas": iteracoes_rodadas,
            "iteracoes_totais": iteracoes_expansao + iteracoes_rodadas,
        }
        return resultado, etapas

    def calcular(self, mensagem: str) -> str:
        """Calcula e retorna o hash hexadecimal da mensagem."""
        resultado, _ = self.calcular_com_etapas(mensagem)
        return resultado


def menu_hash():
    while True:
        print("\n" + "=" * 30)
        print("=== TESTE: HASH SHA-256 ===")
        print("1. Calcular hash de uma mensagem")
        print("0. Sair")
        print("=" * 30)

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "0":
            print("\nEncerrando o programa...")
            break
        if opcao == "1":
            print('\nExemplo de entrada: "abc"')
            mensagem = input("Digite a mensagem: ")
            sha256 = SHA256()
            resultado, etapas = sha256.calcular_com_etapas(mensagem)

            print("\n--- Etapas do SHA-256 ---")
            print("1. Codificação da mensagem em bytes UTF-8.")
            print(
                f"   Entrada: {etapas['bytes_entrada']} bytes "
                f"({etapas['bits_entrada']} bits)."
            )
            print("2. Preenchimento: adiciona 1 bit, zeros e o tamanho original.")
            print(
                f"   Foram adicionados {etapas['bytes_preenchimento']} bytes; "
                f"total de {etapas['blocos']} bloco(s) de 512 bits."
            )
            print("3. Cada bloco passa pela expansão das palavras e por 64 rodadas.")
            print(f"   Rodadas processadas: {etapas['rodadas_por_bloco']} por bloco.")
            print("4. Estado final convertido para hexadecimal.")
            print(f"\nHash SHA-256: {resultado}")
            print("\n--- Medição da complexidade ---")
            print(f"n = {etapas['bytes_entrada']} byte(s) na entrada.")
            print(
                f"B = ceil((n + 9) / 64) = {etapas['blocos']} "
                "bloco(s) de 512 bits."
            )
            print(
                f"Expansão: {etapas['iteracoes_expansao']} iterações "
                "(48 por bloco)."
            )
            print(
                f"Rodadas: {etapas['iteracoes_rodadas']} iterações "
                "(64 por bloco)."
            )
            print(f"Total contado: {etapas['iteracoes_totais']} iterações.")
            print(
                "Derivação: T(n) = 48B + 64B = 112B; "
                "B cresce proporcionalmente a n."
            )
            print("Complexidade de tempo: O(n). Espaço: O(n).")
        else:
            print("\nOpção inválida. Tente novamente.")


if __name__ == "__main__":
    menu_hash()
