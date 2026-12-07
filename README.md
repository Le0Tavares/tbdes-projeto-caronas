
# Sistema de Gestão de Caronas Universitárias Intermunicipais

Projeto final da disciplina de Tópicos em Bancos de Dados e Engenharia de Software da UFSCar.

**Professor:** André de Freitas Smaira

## Integrantes

- Leonardo Almeida Tavares — RA 834318
- Leonardo Volpe Ramos — RA 821802
- Nicolas Emanuel Uliano — RA 821621

## 1. Sobre o projeto

O sistema foi desenvolvido para centralizar a oferta e a reserva de caronas universitárias intermunicipais, permitindo o controle das vagas disponíveis e o rateio automático dos custos de deslocamento entre os passageiros confirmados.

A aplicação é executada por meio de uma interface em linha de comando (CLI), desenvolvida em Python e integrada a um banco de dados relacional PostgreSQL.

## 2. Funcionalidades

- Cadastro de usuários;
- Cadastro de veículos;
- Oferta de viagens;
- Consulta de viagens disponíveis;
- Reserva de vagas;
- Cancelamento de reservas;
- Conclusão de viagens;
- Registro de avaliações.

## 3. Regras de negócio

- RN01: Impedir a oferta e a reserva de vagas acima da capacidade permitida.
- RN02: Impedir que o motorista reserve uma vaga na própria viagem.
- RN03: Recalcular automaticamente o rateio após reservas e cancelamentos.
- RN04: Impedir reservas confirmadas duplicadas.
- RN05: Permitir avaliações somente em viagens concluídas e por passageiros participantes.

## 4. Ambiente de desenvolvimento e testes

- Sistema operacional: Windows 10 Pro;
- Python: 3.14.4;
- PostgreSQL: 19.0;
- psycopg2-binary: 2.9.13;
- Editor de código: Visual Studio Code (VSCode);
- Controle de versão: git version 2.56.1.windows.2.

## 5. Estrutura do repositório

- `01_ddl.sql`: criação das tabelas, chaves e restrições do banco de dados.
- `02_dml.sql`: inserção dos dados iniciais de demonstração.
- `app.py`: código-fonte da aplicação e implementação das regras de negócio.
- `requirements.txt`: dependências da aplicação.
- `.gitignore`: arquivos e diretórios ignorados pelo Git.
- `README.md`: instruções de instalação e execução.

## 6. Instalação e configuração

### 6.1 Pré-requisitos

Instalar:

- Python 3.14;
- PostgreSQL 19;
- Git.

Durante a instalação do PostgreSQL, configurar o usuário `postgres`, definir uma senha e manter a porta padrão 5432.

Os comandos `python`, `git` e `psql` devem estar disponíveis no PATH do Windows.

Caso o comando `psql` não seja reconhecido pelo PowerShell,
execute:

```powershell
$env:Path += ";C:\Program Files\PostgreSQL\19\bin"
```

Caso o PostgreSQL esteja instalado em outro diretório ou
versão, adapte o caminho conforme a instalação.

### 6.2 Clonar o repositório

No PowerShell, executar:

```powershell
git clone https://github.com/Le0Tavares/tbdes-projeto-caronas.git
cd tbdes-projeto-caronas
```

### 6.3 Instalar as dependências

```powershell
python -m pip install -r requirements.txt
```

### 6.4 Criar o banco de dados

```powershell
psql -U postgres -d postgres
```

Informar a senha definida durante a instalação do PostgreSQL.

Em seguida, executar:

```sql
CREATE DATABASE caronas_ufscar;
```

Sair do PostgreSQL:

```sql
\q
```

### 6.5 Executar os scripts SQL

Executar os arquivos na seguinte ordem:

```powershell
psql -U postgres -d caronas_ufscar -v ON_ERROR_STOP=1 -f 01_ddl.sql
```

```powershell
psql -U postgres -d caronas_ufscar -v ON_ERROR_STOP=1 -f 02_dml.sql
```

Os scripts devem ser executados uma única vez sobre um banco de dados vazio.

### 6.6 Verificar o banco de dados

```powershell
psql -U postgres -d caronas_ufscar
```

```sql
\dt
```

O banco deverá conter cinco tabelas:

- usuario;
- veiculo;
- viagem;
- reserva;
- avaliacao.

Após a execução dos scripts iniciais, o banco deverá conter 6 usuários, 3 veículos, 4 viagens, 7 reservas e 2 avaliações.

Sair do PostgreSQL com `\q`.

## 7. Executar a aplicação

No PowerShell, dentro da pasta do projeto:

```powershell
python app.py
```

Informar a senha do PostgreSQL quando solicitada.

A senha não é armazenada no código-fonte nem no repositório.

A aplicação utiliza os seguintes parâmetros de conexão:

- Host: localhost
- Porta: 5432
- Banco: caronas_ufscar
- Usuário: postgres

### Menu principal

```text
=============================================
       SISTEMA DE CARONAS - UFSCAR
=============================================
1 - Cadastrar usuario
2 - Cadastrar veiculo
3 - Ofertar viagem
4 - Consultar viagens disponiveis
5 - Reservar vaga
6 - Cancelar reserva
7 - Concluir viagem
8 - Registrar avaliacao
0 - Sair
=============================================
```

## 8. Roteiro de demonstração

Com os dados iniciais carregados e as datas das viagens ainda válidas, é possível verificar:

1. Consultar as viagens disponíveis pela opção 4.
2. Tentar reservar a viagem 1 utilizando o passageiro 1, que é o motorista.
3. Tentar reservar a viagem 1 utilizando o passageiro 2, que já possui uma reserva.
4. Reservar a viagem 1 utilizando o passageiro 3. O valor rateado deverá passar de R$ 45,00 para R$ 30,00.
5. Tentar uma nova reserva na viagem lotada.
6. Cancelar a reserva criada no passo 4, utilizando o identificador retornado pela aplicação. O rateio deverá retornar a R$ 45,00.
7. Tentar registrar uma avaliação da viagem 3 utilizando o passageiro 6, que não participou dessa viagem.

## 9. Modelagem do banco de dados

O banco é composto por cinco entidades principais:

- USUARIO
- VEICULO
- VIAGEM
- RESERVA
- AVALIACAO

A integridade dos dados é garantida por chaves primárias, chaves estrangeiras, restrições de domínio e unicidade.

As operações críticas de reserva e cancelamento utilizam controle transacional, garantindo a consistência dos dados durante o recálculo do rateio e a atualização das vagas disponíveis.

A documentação detalhada dos requisitos, casos de uso, modelo conceitual e modelo relacional encontra-se no relatório em PDF entregue pelo grupo.
