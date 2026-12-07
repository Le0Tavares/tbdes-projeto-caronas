START TRANSACTION;

-- Cadastro de usuarios
INSERT INTO usuario
    (nome, email, telefone, vinculo_academico)
VALUES
    ('Carlos Silva', 'carlos@example.com', '16900000001', 'Graduacao'),
    ('Ana Souza', 'ana@example.com', '16900000002', 'Graduacao'),
    ('Pedro Santos', 'pedro@example.com', '16900000003', 'Graduacao'),
    ('Mariana Costa', 'mariana@example.com', '16900000004', 'Pos-Graduacao'),
    ('Lucas Oliveira', 'lucas@example.com', '16900000005', 'Graduacao'),
    ('Julia Almeida', 'julia@example.com', '16900000006', 'Docente');

-- Cadastro de veiculos
INSERT INTO veiculo
    (placa, id_usuario, modelo, cor, capacidade)
VALUES
    ('ABC1D23', 1, 'Volkswagen Polo', 'Branco', 4),
    ('DEF4G56', 3, 'Fiat Argo', 'Prata', 4),
    ('GHI7J89', 5, 'Ford Fiesta', 'Preto', 4);

-- Cadastro de viagens
INSERT INTO viagem
    (placa_veiculo, origem, destino, data_saida,
     hora_saida, vagas_ofertadas, custo_base, status)
VALUES
    ('ABC1D23', 'Sao Carlos', 'Ribeirao Preto',
     CURRENT_DATE + 7, '14:00', 3, 90.00, 'ABERTA'),

    ('DEF4G56', 'Sao Carlos', 'Araraquara',
     CURRENT_DATE + 8, '18:00', 2, 40.00, 'LOTADA'),

    ('GHI7J89', 'Campinas', 'Sao Carlos',
     CURRENT_DATE - 7, '08:00', 3, 120.00, 'CONCLUIDA'),

    ('ABC1D23', 'Sao Carlos', 'Sao Paulo',
     CURRENT_DATE + 10, '07:00', 4, 200.00, 'ABERTA');

-- Cadastro de reservas
INSERT INTO reserva
    (id_viagem, id_passageiro, status, valor_rateado)
VALUES
    (1, 2, 'CONFIRMADA', 45.00),
    (1, 4, 'CONFIRMADA', 45.00),
    (2, 1, 'CONFIRMADA', 20.00),
    (2, 6, 'CONFIRMADA', 20.00),
    (3, 2, 'CONFIRMADA', 60.00),
    (3, 4, 'CONFIRMADA', 60.00),
    (1, 6, 'CANCELADA', 0.00);

-- Cadastro de avaliacoes
INSERT INTO avaliacao
    (id_viagem, id_avaliador, nota, comentario)
VALUES
    (3, 2, 5, 'Motorista pontual e viagem tranquila.'),
    (3, 4, 4, 'Boa viagem e valor justo.');

COMMIT;
