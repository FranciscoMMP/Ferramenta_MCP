# Architecture Decision Records — LabIF

---

## ADR-01: Arquitetura em Camadas (N-Tier) com API REST

**Contexto:**
O sistema LabIF possui múltiplos módulos funcionais (laboratórios, equipamentos, reservas, manutenções, licenças, relatórios) que devem ser acessados por quatro perfis distintos de usuários (Administrador, Técnico, Professor, Coordenador). É necessário garantir separação de responsabilidades, facilidade de manutenção e possibilidade de evolução independente de cada camada.

**Decisão:**
Adotar a Arquitetura em Camadas (N-Tier) com três camadas bem definidas — apresentação (Frontend SPA), lógica de negócio (API REST) e dados (banco relacional) — comunicando-se por meio de interfaces REST padronizadas.

**Status:** Aceita

**Consequências:**
- Separação clara de responsabilidades, permitindo que equipes diferentes trabalhem em camadas distintas
- Facilidade de manutenção e evolução independente de cada camada
- Maior complexidade inicial de configuração e infraestrutura em comparação com uma arquitetura monolítica simples
- Latência adicional nas comunicações entre camadas

---

## ADR-02: Autenticação via SUAP (OAuth 2.0)

**Contexto:**
Os usuários do sistema (Administrador, Técnico, Professor, Coordenador) já possuem credenciais institucionais no SUAP (Sistema Unificado de Administração Pública). É desejável evitar a criação de um mecanismo de autenticação próprio, reduzindo riscos de segurança e simplificando a experiência do usuário. O requisito RNF003 exige explicitamente essa integração.

**Decisão:**
Utilizar o protocolo OAuth 2.0 com o SUAP como provedor de identidade, delegando toda a autenticação ao sistema institucional e importando dados de perfil (matrícula, nome, cargo/vínculo) para determinação automática do papel do usuário no LabIF.

**Status:** Aceita

**Consequências:**
- Eliminação da necessidade de gerenciamento de credenciais próprio
- Experiência de Single Sign-On (SSO) para os usuários
- Dependência direta da disponibilidade do serviço SUAP; caso o SUAP esteja fora do ar, nenhum usuário conseguirá efetuar login no sistema
- Necessidade de negociação com a equipe de TI do IFBA para liberação e configuração do acesso à API OAuth 2.0 do SUAP

---

## ADR-03: Controle de Acesso Baseado em Papéis (RBAC)

**Contexto:**
O sistema atende a quatro perfis de usuários com permissões distintas: Administradores gerenciam laboratórios e equipamentos; Técnicos executam manutenções; Professores solicitam reservas; e Coordenadores aprovam ou rejeitam reservas e acessam relatórios. É necessário um mecanismo robusto que garanta que cada usuário acesse apenas as funcionalidades pertinentes ao seu perfil.

**Decisão:**
Implementar controle de acesso baseado em papéis (Role-Based Access Control — RBAC) com quatro papéis predefinidos (Administrador, Técnico, Professor, Coordenador), onde cada papel possui um conjunto específico de permissões mapeadas para os endpoints da API REST.

**Status:** Aceita

**Consequências:**
- Controle granular e centralizado de permissões por perfil de usuário
- Facilidade de auditoria, pois cada ação fica vinculada ao papel e à identidade do usuário
- Rigidez na definição de papéis; caso surjam necessidades de permissões intermediárias, será necessário reestruturar o modelo
- Necessidade de manutenção contínua das regras de autorização à medida que novos módulos forem adicionados

---

## ADR-04: Verificação Automática de Conflitos de Reserva

**Contexto:**
O sistema de reservas de laboratórios (RQF003) precisa garantir que não ocorram sobreposições de horários para o mesmo laboratório. Múltiplos Professores podem tentar reservar o mesmo laboratório simultaneamente, o que exige um mecanismo confiável de detecção de conflitos para evitar duplicidade de agendamentos.

**Decisão:**
Implementar verificação automática de conflitos no backend, utilizando consultas transacionais ao banco de dados com bloqueio pessimista no momento da criação de uma reserva, garantindo atomicidade na verificação e registro.

**Status:** Aceita

**Consequências:**
- Prevenção confiável de conflitos de agendamento, garantindo integridade dos dados de reserva
- Possibilidade de sugerir horários alternativos automaticamente quando um conflito for detectado
- Possível degradação de desempenho sob alta concorrência, uma vez que o bloqueio pessimista pode serializar requisições simultâneas
- Maior complexidade na implementação das transações e na gestão de deadlocks no banco de dados

---

## ADR-05: Banco de Dados Relacional com Integridade Referencial

**Contexto:**
O sistema LabIF manipula entidades fortemente interrelacionadas: laboratórios contêm equipamentos, equipamentos possuem licenças de software e histórico de manutenções, reservas vinculam laboratórios a Professores e Coordenadores, e logs de auditoria registram ações sobre todas as entidades. O requisito RNF002 exige persistência relacional com integridade referencial e rastreabilidade.

**Decisão:**
Utilizar o PostgreSQL como sistema de gerenciamento de banco de dados relacional, com definição rigorosa de chaves estrangeiras, constraints de integridade, índices otimizados e suporte a transações ACID para garantir consistência dos dados.

**Status:** Aceita

**Consequências:**
- Garantia de consistência e integridade referencial entre as entidades do sistema
- Suporte robusto a transações ACID, essencial para operações críticas como registro de reservas e manutenções
- Menor flexibilidade para mudanças de esquema em comparação com bancos NoSQL, exigindo migrações planejadas
- Possíveis gargalos de desempenho em consultas complexas envolvendo múltiplos joins

---

## ADR-06: Sistema de Notificações por E-mail

**Contexto:**
Diversos fluxos do sistema exigem comunicação automatizada: Coordenadores precisam ser notificados sobre novas solicitações de reserva (RQF003), Técnicos precisam receber alertas sobre ordens de manutenção designadas (RQF004), e Professores precisam ser informados sobre a aprovação ou rejeição de suas reservas. O servidor SMTP institucional do IFBA está disponível para esse fim.

**Decisão:**
Implementar um serviço de notificações assíncrono integrado ao servidor SMTP institucional do IFBA, com fila de mensagens para garantir a entrega e templates padronizados para cada tipo de notificação.

**Status:** Aceita

**Consequências:**
- Comunicação automática e ágil entre os atores do sistema
- Rastreabilidade das notificações enviadas, permitindo auditoria do fluxo de comunicação
- Dependência da disponibilidade e configuração do servidor SMTP institucional
- Possibilidade de e-mails serem classificados como spam ou não serem entregues

---

## ADR-07: Geração de Relatórios com Exportação PDF e CSV

**Contexto:**
O requisito RQF008 estabelece a necessidade de relatórios operacionais abrangentes — ocupação de laboratórios, disponibilidade, histórico de manutenções e utilização de equipamentos — que devem ser exportáveis nos formatos PDF e CSV para uso gerencial e institucional. Os perfis Administrador e Coordenador são os principais consumidores desses relatórios.

**Decisão:**
Implementar um módulo de relatórios no backend com geração server-side, utilizando bibliotecas especializadas para a criação de documentos PDF formatados e arquivos CSV estruturados, com filtros por período, laboratório e tipo de relatório.

**Status:** Proposto

**Consequências:**
- Disponibilização de dados formatados e prontos para análise gerencial
- Flexibilidade de formatos (PDF para apresentação formal, CSV para manipulação em planilhas)
- Carga computacional significativa no servidor durante a geração de relatórios complexos
- Necessidade de manutenção contínua dos templates de relatórios

---

## ADR-08: Registro de Logs de Auditoria

**Contexto:**
O requisito RNF005 exige que todas as operações críticas do sistema (criação, edição e exclusão de registros) sejam registradas com identificação do usuário, data, hora e ação realizada. Esse registro é essencial para conformidade com as políticas institucionais do IFBA e para investigação de incidentes. Todos os perfis de usuários (Administrador, Técnico, Professor, Coordenador) têm suas ações registradas.

**Decisão:**
Implementar um sistema de logging em camada de middleware na API REST, interceptando automaticamente todas as operações de escrita (POST, PUT, DELETE) e registrando os metadados relevantes em uma tabela dedicada de auditoria no banco de dados.

**Status:** Proposto

**Consequências:**
- Rastreabilidade completa de todas as operações críticas
- Implementação transparente via middleware, sem necessidade de modificação da lógica de negócio existente
- Aumento progressivo no volume de dados armazenados no banco, exigindo estratégia de retenção e arquivamento periódico
- Possível impacto na performance das operações de escrita
