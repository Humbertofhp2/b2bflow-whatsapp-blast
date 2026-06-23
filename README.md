# Desafio de Estágio Python - b2bflow ⚡

Repositório destinado ao desafio técnico para a vaga de Estágio em Desenvolvimento Python. A aplicação consiste em ler contatos de um banco de dados Supabase e disparar notificações personalizadas via Z-API de forma automatizada.

## 🚀 Tecnologias e Recursos
* **Python 3.10+**
* **Supabase** (PostgreSQL Gerenciado)
* **Z-API** (Integração WhatsApp)
* **Requests & Python-Dotenv**

---

## 🗄️ Setup da Tabela (Supabase)

Para reproduzir este projeto, crie uma tabela chamada `contatos` no editor SQL do seu painel Supabase utilizando o seguinte script:

```sql
create table contatos (
  id bigint generated always as identity primary key,
  nome text not null,
  telefone text not null,
  created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

-- Inserção de dados de teste (Até 3 registros conforme regra do desafio)
insert into contatos (nome, telefone) values 
('Humberto Betão', '5511999999999'),
('Marcelo Baldi', '5511888888888'),
('Suporte b2bflow', '5511777777777');