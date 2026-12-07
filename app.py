
import psycopg2
from getpass import getpass
from datetime import date, datetime
from decimal import Decimal


def conectar():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="caronas_ufscar",
        user="postgres",
        password=getpass("Senha do PostgreSQL: ")
    )

def cadastrar_usuario(cursor):
    nome = input("Nome: ").strip()
    email = input("E-mail: ").strip().lower()
    telefone = input("Telefone: ").strip()

    print("1 - Graduacao")
    print("2 - Pos-Graduacao")
    print("3 - Docente")
    print("4 - Tecnico")

    vinculos = {
        "1": "Graduacao",
        "2": "Pos-Graduacao",
        "3": "Docente",
        "4": "Tecnico"
    }

    opcao = input("Vinculo academico: ")

    if opcao not in vinculos:
        raise ValueError("Vinculo academico invalido.")

    if not nome or not email or not telefone:
        raise ValueError("Preencha todos os campos.")

    cursor.execute("""
        INSERT INTO usuario
            (nome, email, telefone, vinculo_academico)
        VALUES (%s, %s, %s, %s)
        RETURNING id_usuario;
    """, (nome, email, telefone, vinculos[opcao]))

    print("Usuario cadastrado. ID:", cursor.fetchone()[0])

def cadastrar_veiculo(cursor):
    id_usuario = int(input("ID do proprietario: "))
    placa = input("Placa: ").strip().upper().replace("-", "")
    modelo = input("Modelo: ").strip()
    cor = input("Cor: ").strip()
    capacidade = int(input("Capacidade de passageiros: "))

    if len(placa) != 7 or not placa.isalnum():
        raise ValueError("Placa invalida.")

    if not modelo or not cor or capacidade <= 0:
        raise ValueError("Dados do veiculo invalidos.")

    cursor.execute("""
        INSERT INTO veiculo
            (placa, id_usuario, modelo, cor, capacidade)
        VALUES (%s, %s, %s, %s, %s);
    """, (placa, id_usuario, modelo, cor, capacidade))

    print("Veiculo cadastrado com sucesso!")

def ofertar_viagem(cursor):
    motorista = int(input("ID do motorista: "))
    placa = input("Placa do veiculo: ").strip().upper().replace("-", "")
    origem = input("Cidade de origem: ").strip()
    destino = input("Cidade de destino: ").strip()

    data_saida = date.fromisoformat(
        input("Data de saida (AAAA-MM-DD): ")
    )

    hora_saida = datetime.strptime(
        input("Horario (HH:MM): "), "%H:%M"
    ).time()

    vagas = int(input("Quantidade de vagas: "))
    custo = Decimal(input("Custo total (R$): ").replace(",", "."))

    cursor.execute("""
        SELECT capacidade, id_usuario
        FROM veiculo
        WHERE placa = %s;
    """, (placa,))

    veiculo = cursor.fetchone()

    if veiculo is None:
        raise ValueError("Veiculo nao encontrado.")

    capacidade, proprietario = veiculo

    if motorista != proprietario:
        raise ValueError("O veiculo nao pertence ao motorista.")

    if vagas <= 0 or vagas > capacidade:
        raise ValueError("Quantidade de vagas invalida.")

    if not custo.is_finite() or custo < 0:
        raise ValueError("Custo invalido.")

    if not origem or not destino:
        raise ValueError("Informe a origem e o destino.")

    if origem.casefold() == destino.casefold():
        raise ValueError("Origem e destino devem ser diferentes.")

    if datetime.combine(data_saida, hora_saida) <= datetime.now():
        raise ValueError("A viagem deve ocorrer no futuro.")

    cursor.execute("""
        INSERT INTO viagem
            (placa_veiculo, origem, destino, data_saida,
             hora_saida, vagas_ofertadas, custo_base)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id_viagem;
    """, (placa, origem, destino, data_saida,
          hora_saida, vagas, custo))

    print("Viagem cadastrada. ID:", cursor.fetchone()[0])


def consultar_viagens(cursor):
    cursor.execute("""
        SELECT v.id_viagem,
               v.origem,
               v.destino,
               v.data_saida,
               v.hora_saida,
               u.nome,
               ve.modelo,
               ve.placa,
               v.vagas_ofertadas - COUNT(r.id_reserva),
               v.custo_base,
               CASE
                   WHEN COUNT(r.id_reserva) > 0
                   THEN ROUND(v.custo_base / COUNT(r.id_reserva), 2)
                   ELSE NULL
               END
        FROM viagem v
        JOIN veiculo ve ON v.placa_veiculo = ve.placa
        JOIN usuario u ON ve.id_usuario = u.id_usuario
        LEFT JOIN reserva r
            ON v.id_viagem = r.id_viagem
            AND r.status = 'CONFIRMADA'
        WHERE v.status = 'ABERTA'
          AND v.data_saida + v.hora_saida > CURRENT_TIMESTAMP
        GROUP BY v.id_viagem, u.nome, ve.modelo, ve.placa
        ORDER BY v.data_saida, v.hora_saida;
    """)

    viagens = cursor.fetchall()

    if not viagens:
        print("Nenhuma viagem disponivel.")
        return

    for v in viagens:
        print("-" * 45)
        print(f"ID: {v[0]}")
        print(f"Trajeto: {v[1]} -> {v[2]}")
        print(f"Saida: {v[3]:%d/%m/%Y} as {v[4]}")
        print(f"Motorista: {v[5]}")
        print(f"Veiculo: {v[6]} - {v[7]}")
        print(f"Vagas livres: {v[8]}")
        print(f"Custo total: R$ {v[9]:.2f}")

        if v[10] is None:
            print("Rateio atual: sem passageiros")
        else:
            print(f"Rateio atual: R$ {v[10]:.2f}")

def recalcular_rateio(cursor, id_viagem):
    cursor.execute("""
        SELECT custo_base, vagas_ofertadas
        FROM viagem
        WHERE id_viagem = %s;
    """, (id_viagem,))

    custo, vagas = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*)
        FROM reserva
        WHERE id_viagem = %s
          AND status = 'CONFIRMADA';
    """, (id_viagem,))

    confirmados = cursor.fetchone()[0]

    if confirmados > 0:
        cursor.execute("""
            UPDATE reserva
            SET valor_rateado = ROUND(%s / %s, 2)
            WHERE id_viagem = %s
              AND status = 'CONFIRMADA';
        """, (custo, confirmados, id_viagem))

    if confirmados >= vagas:
        status = "LOTADA"
    else:
        status = "ABERTA"

    cursor.execute("""
        UPDATE viagem
        SET status = %s
        WHERE id_viagem = %s
          AND status <> 'CONCLUIDA';
    """, (status, id_viagem))

def reservar_vaga(cursor):
    passageiro = int(input("ID do passageiro: "))
    viagem = int(input("ID da viagem: "))

    cursor.execute("""
        SELECT v.status, v.vagas_ofertadas, ve.id_usuario,
               v.data_saida + v.hora_saida > CURRENT_TIMESTAMP
        FROM viagem v
        JOIN veiculo ve ON v.placa_veiculo = ve.placa
        WHERE v.id_viagem = %s
        FOR UPDATE OF v;
    """, (viagem,))

    dados = cursor.fetchone()

    if dados is None:
        raise ValueError("Viagem nao encontrada.")

    status, vagas, motorista, futura = dados

    if passageiro == motorista:
        raise ValueError("Motorista nao pode reservar a propria viagem.")

    if status != "ABERTA" or not futura:
        raise ValueError("Viagem indisponivel para reserva.")

    cursor.execute("""
        SELECT COUNT(*)
        FROM reserva
        WHERE id_viagem = %s
          AND id_passageiro = %s
          AND status = 'CONFIRMADA';
    """, (viagem, passageiro))

    if cursor.fetchone()[0] > 0:
        raise ValueError("Passageiro ja possui reserva confirmada.")

    cursor.execute("""
        SELECT COUNT(*)
        FROM reserva
        WHERE id_viagem = %s
          AND status = 'CONFIRMADA';
    """, (viagem,))

    if cursor.fetchone()[0] >= vagas:
        raise ValueError("Viagem lotada.")

    cursor.execute("""
        INSERT INTO reserva (id_viagem, id_passageiro)
        VALUES (%s, %s)
        RETURNING id_reserva;
    """, (viagem, passageiro))

    id_reserva = cursor.fetchone()[0]

    recalcular_rateio(cursor, viagem)

    cursor.execute("""
        SELECT valor_rateado
        FROM reserva
        WHERE id_reserva = %s;
    """, (id_reserva,))

    valor = cursor.fetchone()[0]

    print("Reserva confirmada!")
    print(f"ID da reserva: {id_reserva}")
    print(f"Valor rateado: R$ {valor:.2f}")



def cancelar_reserva(cursor):
    passageiro = int(input("ID do passageiro: "))
    reserva = int(input("ID da reserva: "))

    cursor.execute("""
        SELECT id_viagem
        FROM reserva
        WHERE id_reserva = %s
          AND id_passageiro = %s;
    """, (reserva, passageiro))

    dados = cursor.fetchone()

    if dados is None:
        raise ValueError("Reserva nao encontrada para este passageiro.")

    id_viagem = dados[0]

    cursor.execute("""
        SELECT status
        FROM viagem
        WHERE id_viagem = %s
        FOR UPDATE;
    """, (id_viagem,))

    if cursor.fetchone()[0] == "CONCLUIDA":
        raise ValueError("A viagem ja foi concluida.")

    cursor.execute("""
        UPDATE reserva
        SET status = 'CANCELADA',
            valor_rateado = 0
        WHERE id_reserva = %s
          AND id_passageiro = %s
          AND status = 'CONFIRMADA';
    """, (reserva, passageiro))

    if cursor.rowcount == 0:
        raise ValueError("A reserva nao esta confirmada.")

    recalcular_rateio(cursor, id_viagem)

    print("Reserva cancelada com sucesso!")



def concluir_viagem(cursor):
    motorista = int(input("ID do motorista: "))
    viagem = int(input("ID da viagem: "))

    cursor.execute("""
        SELECT v.status, ve.id_usuario,
               v.data_saida + v.hora_saida <= CURRENT_TIMESTAMP
        FROM viagem v
        JOIN veiculo ve ON v.placa_veiculo = ve.placa
        WHERE v.id_viagem = %s
        FOR UPDATE OF v;
    """, (viagem,))

    dados = cursor.fetchone()

    if dados is None:
        raise ValueError("Viagem nao encontrada.")

    status, proprietario, iniciada = dados

    if motorista != proprietario:
        raise ValueError("Somente o motorista pode concluir a viagem.")

    if status == "CONCLUIDA":
        raise ValueError("A viagem ja foi concluida.")

    if not iniciada:
        raise ValueError("A viagem ainda nao ocorreu.")

    cursor.execute("""
        UPDATE viagem
        SET status = 'CONCLUIDA'
        WHERE id_viagem = %s;
    """, (viagem,))

    print("Viagem concluida com sucesso!")



def registrar_avaliacao(cursor):
    avaliador = int(input("ID do passageiro: "))
    viagem = int(input("ID da viagem: "))
    nota = int(input("Nota de 1 a 5: "))
    comentario = input("Comentario: ")

    if nota < 1 or nota > 5:
        raise ValueError("A nota deve estar entre 1 e 5.")

    cursor.execute("""
        SELECT v.id_viagem
        FROM viagem v
        JOIN reserva r ON v.id_viagem = r.id_viagem
        WHERE v.id_viagem = %s
          AND v.status = 'CONCLUIDA'
          AND r.id_passageiro = %s
          AND r.status = 'CONFIRMADA';
    """, (viagem, avaliador))

    if cursor.fetchone() is None:
        raise ValueError("Avaliacao nao permitida para este passageiro.")

    cursor.execute("""
        INSERT INTO avaliacao
            (id_viagem, id_avaliador, nota, comentario)
        VALUES (%s, %s, %s, %s);
    """, (viagem, avaliador, nota, comentario))

    print("Avaliacao registrada com sucesso!")



def menu():
    print("\n" + "=" * 45)
    print("       SISTEMA DE CARONAS - UFSCAR")
    print("=" * 45)
    print("1 - Cadastrar usuario")
    print("2 - Cadastrar veiculo")
    print("3 - Ofertar viagem")
    print("4 - Consultar viagens disponiveis")
    print("5 - Reservar vaga")
    print("6 - Cancelar reserva")
    print("7 - Concluir viagem")
    print("8 - Registrar avaliacao")
    print("0 - Sair")
    print("=" * 45)



def main():
    try:
        conexao = conectar()

    except psycopg2.Error as erro:
        print("Erro de conexao:", erro)
        return

    operacoes = {
        "1": cadastrar_usuario,
        "2": cadastrar_veiculo,
        "3": ofertar_viagem,
        "4": consultar_viagens,
        "5": reservar_vaga,
        "6": cancelar_reserva,
        "7": concluir_viagem,
        "8": registrar_avaliacao
    }

    print("Conexao realizada com sucesso!")

    try:
        while True:
            menu()
            opcao = input("Escolha uma opcao: ").strip()

            if opcao == "0":
                print("Programa encerrado.")
                break

            if opcao not in operacoes:
                print("Opcao invalida.")
                continue

            try:
                with conexao.cursor() as cursor:
                    operacoes[opcao](cursor)

                conexao.commit()

            except (ValueError, ArithmeticError) as erro:
                conexao.rollback()
                print("Operacao recusada:", erro)

            except psycopg2.Error as erro:
                conexao.rollback()
                print("Erro no banco de dados:", erro.diag.message_primary or erro)

    except (KeyboardInterrupt, EOFError):
        conexao.rollback()
        print("\nPrograma encerrado.")

    finally:
        conexao.close()


if __name__ == "__main__":
    main()
