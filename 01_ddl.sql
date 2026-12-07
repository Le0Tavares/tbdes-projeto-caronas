
START TRANSACTION;

-- Tabela de usuarios
CREATE TABLE usuario (
    id_usuario SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefone VARCHAR(20) NOT NULL,
    vinculo_academico VARCHAR(30) NOT NULL,
    CHECK (vinculo_academico IN (
        'Graduacao', 'Pos-Graduacao', 'Docente', 'Tecnico'
    ))
);

-- Tabela de veiculos
CREATE TABLE veiculo (
    placa VARCHAR(7) PRIMARY KEY,
    id_usuario INT NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    cor VARCHAR(30) NOT NULL,
    capacidade INT NOT NULL CHECK (capacidade > 0),
    FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- Tabela de viagens
CREATE TABLE viagem (
    id_viagem SERIAL PRIMARY KEY,
    placa_veiculo VARCHAR(7) NOT NULL,
    origem VARCHAR(100) NOT NULL,
    destino VARCHAR(100) NOT NULL,
    data_saida DATE NOT NULL,
    hora_saida TIME NOT NULL,
    vagas_ofertadas INT NOT NULL CHECK (vagas_ofertadas > 0),
    custo_base NUMERIC(10,2) NOT NULL CHECK (custo_base >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'ABERTA',
    FOREIGN KEY (placa_veiculo) REFERENCES veiculo(placa),
    CHECK (origem <> destino),
    CHECK (status IN ('ABERTA', 'LOTADA', 'CONCLUIDA'))
);

-- Tabela de reservas
CREATE TABLE reserva (
    id_reserva SERIAL PRIMARY KEY,
    id_viagem INT NOT NULL,
    id_passageiro INT NOT NULL,
    data_hora_solicitacao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'CONFIRMADA',
    valor_rateado NUMERIC(10,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (id_viagem) REFERENCES viagem(id_viagem),
    FOREIGN KEY (id_passageiro) REFERENCES usuario(id_usuario),
    CHECK (valor_rateado >= 0),
    CHECK (status IN ('CONFIRMADA', 'CANCELADA'))
);

-- Tabela de avaliacoes
CREATE TABLE avaliacao (
    id_avaliacao SERIAL PRIMARY KEY,
    id_viagem INT NOT NULL,
    id_avaliador INT NOT NULL,
    nota INT NOT NULL CHECK (nota BETWEEN 1 AND 5),
    comentario TEXT,
    data_avaliacao DATE NOT NULL DEFAULT CURRENT_DATE,
    FOREIGN KEY (id_viagem) REFERENCES viagem(id_viagem),
    FOREIGN KEY (id_avaliador) REFERENCES usuario(id_usuario),
    UNIQUE (id_viagem, id_avaliador)
);

-- Impede reservas confirmadas duplicadas
CREATE UNIQUE INDEX idx_reserva_confirmada
ON reserva (id_viagem, id_passageiro)
WHERE status = 'CONFIRMADA';

COMMIT;
