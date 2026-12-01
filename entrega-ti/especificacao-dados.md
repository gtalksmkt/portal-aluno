# Portal do Aluno — Especificação de dados por tela

Referência visual: `portal-aluno/index.html`. Abra em `http://localhost:8790`.

Este documento lista **quais dados cada tela precisa** e **qual regra ela segue**, para a TI ligar o protótipo ao sistema real.

O que está entre colchetes no protótipo (ex.: `[PREÇO]`) está listado em `marcadores-para-preencher.xlsx`.

## 1. Regras gerais

- **Cores:** só as cores do brandbook do Grupo Talks:
  - principais: #F51627 e #333333;
  - Ped Talks: #0074F2;
  - Intensive Talks: #92FF29;
  - Experience Talks: #D31C2B;
  - apoio: #A50216, #F1F1F1, #F5EE16, #00E9F4, #EAFF29, #FF6700, #363636.
- **Modos claro e escuro:** a escolha do aluno fica salva.
- **Dois modelos de página de curso:**
  - **Preparatório** (TEME, TEMI, TEP, TECM): abas Módulos · Banco de Questões e Simulados · Flashcards · Material de apoio · Meu desempenho · Tutoriais.
  - **Demais cursos:** só as abas Módulos e Material de apoio.
  - **Curso presencial:** abas O evento · Material de apoio.
- **Progresso** = aulas concluídas ÷ total de aulas do curso. O mesmo número aparece em:
  - Minhas matrículas;
  - Meus cursos;
  - página do curso;
  - Certificados.
- **Aula concluída:** automaticamente quando o vídeo chega ao fim, ou manualmente pelo botão "Marcar como concluída" (que também desmarca).
- **Tutoriais por tela:** cada tela tem um tutorial que abre sozinho no primeiro acesso e pelo botão "Como funciona". É preciso guardar, por aluno, quais tutoriais ele já viu.

## 2. Entidades

| Entidade | Campos principais |
|---|---|
| **Aluno** | nome, e-mail, celular, data de nascimento, CRM, UF, especialidade, ano de formatura, foto, preferências (tema, notificações por canal: portal/e-mail/WhatsApp), tutoriais vistos |
| **Curso** | id, nome, tipo (preparatório / curso / presencial / gratuito), especialidade/sub-marca (define a cor), professor(es), validade do acesso, abas disponíveis |
| **Semana ou módulo** | número, título, data de liberação (só preparatórios) |
| **Aula** | id, título, semana/módulo, duração, URL do vídeo, professor, data de liberação, slides/arquivos |
| **Progresso da aula** (por aluno) | assistida (sim/não), posição do vídeo, data |
| **Avaliação da aula** | estrelas (1–5), etiquetas (ex.: "Didática clara"), data |
| **Comentário da aula** | autor, texto, minuto do vídeo (opcional), curtidas, respostas, selo "Professor" |
| **Anotação** (privada) | aula, minuto do vídeo, texto, data de criação/edição |
| **Favorito** | tipo (aula ou questão), referência |
| **Prova / simulado / quiz** | id, título, nº de questões, tempo (até 5h), nota de aprovação (%), data de liberação, se é exclusivo Premium |
| **Questão** | enunciado, imagem, alternativas, gabarito, tema, dificuldade, comentário (vídeo, áudio e/ou texto) |
| **Tentativa** | prova, data, respostas, questões marcadas para revisar, tempo usado, nota, aprovado/reprovado, desempenho por tema |
| **Quiz personalizado** | nome, curso, temas, dificuldade, tempo, quantidade, modo (prova/estudo) |
| **Flashcard** | tema, pergunta, resposta. Revisão: errei/acertei → fácil/médio/difícil e próxima data de revisão |
| **Certificado** | curso, regra (100% das aulas, prova final, presença), data de emissão, carga horária, código de validação, PDF |
| **Evento presencial** | datas, horário, check-in, local, endereço, o que levar, programação, ingresso (código + QR) |
| **Compra** | produto, data, forma de pagamento, parcelas (pagas/total), status (pago/parcelando/boleto em aberto), nota fiscal, 2ª via do boleto |
| **Novidade do curso** | curso, tipo (aula, material, comentário, questões, simulado, aviso, live), título, data de publicação, vista pelo aluno (sim/não) |
| **Campanha patrocinada** | patrocinador, cota (rotativa/master/segmentada), segmentação, período, imagem/vídeo, logo, chamada, texto, link, status de aprovação; exibições e cliques por dia |
| **Notificação** | tipo (aula, live, podcast, produto, novidade), título, texto, data, lida/não lida, link |
| **Chamado de suporte** | assunto, mensagem, status, respostas |

## 3. Telas

**Início**
- Saudação com o nome do aluno.
- **Espaço patrocinado** (topo, em simulação): carrossel com até 3 cotas de patrocinadores, troca a cada 6 s, pausa ao passar o mouse.
  - Cada slide: selo "Patrocinado", logo, chamada (até 60 caracteres), texto de apoio, botão com link rastreado e imagem/vídeo (1600×560 px).
  - Cotas: rotativa (1 de 3), master (exclusiva) e segmentada por especialidade (só alunos de TEME, TEMI, TEP ou TECM).
  - Registrar exibições (slide visível) e cliques por cota; o patrocinador recebe só números agregados (exibições, cliques, CTR), sem dado pessoal.
- Minhas matrículas, com o progresso real:
  - ordem automática pela **novidade mais recente** de cada curso (aula nova, material, resposta do professor, questões, simulado, aviso); empate mantém a ordem da compra;
  - curso com novidade que o aluno ainda não viu ganha borda vermelha e o selo **NOVIDADE** (ou "N NOVIDADES") no topo do card;
  - embaixo do card aparece a última novidade e quando saiu (ex.: "Nova aula · há 2 h");
  - o selo some quando o aluno abre o curso; a posição só muda quando sair outra novidade;
  - a mesma ordem vale para a tela Meus cursos.
- Preparatórios: os matriculados vêm primeiro (pela novidade mais recente), coloridos e desbloqueados (sem selo de matrícula), com o selo "Novidade" quando houver; os outros ficam em preto e branco com cadeado e abrem a compra.
- Cursos online, onde os gratuitos abrem direto.

**Meus cursos**
- Todas as matrículas, com filtros Em andamento · Não iniciadas · Presenciais.

**Página do curso**
- Validade do acesso (contador).
- Progresso.
- "Continuar", que leva à próxima aula não assistida.
- Abas conforme o tipo do curso (ver seção 1).

**Aula (player)**
- Vídeo com o professor no canto.
- Velocidade, ±10 s e legendas.
- Avaliação breve ao terminar.
- Marcar como concluída.
- Favoritar.
- Minhas anotações, presas ao minuto do vídeo:
  - botão "Anotar" nos controles do vídeo (atalho N no teclado) abre um painel logo abaixo do vídeo, sem parar a aula;
  - o minuto é gravado quando o aluno começa a escrever;
  - opção "Pausar o vídeo enquanto escrevo", que fica salva por aluno;
  - Enter salva, Shift+Enter pula linha;
  - cada anotação vira uma marca na barra do vídeo; clicar leva ao minuto;
  - dá para editar e apagar.
- Comentários com minuto do vídeo.
- Lista "Próximas aulas".

**Provas e quizzes**
- Tela de início com o modo prova ou o modo estudo.
- Questões com cronômetro, mapa da prova, "marcar para revisar" e favoritar.
- Resultado com nota, desempenho por tema, mapa de respostas e comentários em vídeo, áudio ou texto.
- O cronômetro pausa enquanto o tutorial estiver aberto.

**Flashcards**
- Números do dia.
- Carta que vira.
- Errei vai para a próxima carta; acertei leva a fácil / médio / difícil.

**Material de apoio**
- Por semana ou módulo, com "Baixar todos" e download individual.
- O portal lembra, por aluno, o que já foi baixado.

**Meu desempenho**
- Painel com visão geral, aulas, questões interativas, quizzes e flashcards, sempre em comparação com a turma.
- Relatório mensal em PDF A4.
- Curso sem atividade mostra um estado vazio.

**Certificados**
- Gerado a partir das matrículas, com a porcentagem real.
- Os emitidos vêm com PDF, código de validação e compartilhamento no LinkedIn.

**Agenda**
- Calendário e lista com lives, aulas novas, presenciais, lançamentos (com compra direta) e compromissos do aluno.

**Notificações**
- Sino com contador.
- Central de notificações.
- Notificação em tempo real.

**Busca**
- Procura em cursos, aulas, produtos e páginas.
- Enter abre o primeiro resultado.

**Meu perfil, Financeiro, Ajuda e suporte, Anotações e favoritos**
- Abrem pelo menu do perfil.
- No celular, abrem pelo botão "Mais" da barra inferior.

**Página de compra**
- Benefícios, conteúdo, professores, depoimentos, preço, parcelas, garantia e "Comprar agora".

**Celular**
- Barra de navegação fixa embaixo: Início · Cursos · Agenda · Certificados · Mais.

## 4. Pontos em aberto

- Espaço patrocinado da home: preços das cotas, regras de aprovação de anúncios e se haverá anúncio de medicamentos (exige seguir as regras da Anvisa para publicidade a prescritores).
- Se TEMI, TEP e TECM terão mentorias.
- Regras exatas de certificado por curso (nota mínima da prova final, carga horária).
- Política de cancelamento e reembolso.
