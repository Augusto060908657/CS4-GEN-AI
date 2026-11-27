---
titulo: POP-02 Troubleshooting de Superaquecimento
tipo_documento: procedimento
falha: Superaquecimento
sensores: temperatura_c, corrente_a
simulado: true
---
# POP-02 — Troubleshooting de Superaquecimento

> Documento simulado, elaborado pela equipe para fins acadêmicos a partir de boas práticas gerais de manutenção de motores de indução. Deve ser substituído ou validado pelos manuais oficiais da Forzy e dos fabricantes.

## Sintomas e assinatura nos sensores
O superaquecimento eleva a temperatura da carcaça e costuma vir acompanhado de aumento da corrente. Na base simulada, a temperatura sobe de 15 a 30 °C acima do normal e a corrente sobe de 2 a 4 A. Rotação e pressão permanecem próximas do baseline. A temperatura nominal da carcaça fica entre 60 e 75 °C, com ciclo térmico diário.

## Verificações iniciais (sem intervenção no equipamento)
1. Separar o ciclo térmico diário normal de uma elevação sustentada: comparar o mesmo horário em dias anteriores.
2. Verificar se a corrente acompanha a temperatura. Corrente alta com temperatura alta indica sobrecarga ou desequilíbrio elétrico. Temperatura alta com corrente normal indica problema de ventilação ou refrigeração.
3. Conferir se houve aumento recente de carga no processo.

## Inspeção em campo (com o equipamento parado e bloqueado)
1. Aplicar o procedimento de bloqueio e etiquetagem (LOTO).
2. Verificar a obstrução das aletas de refrigeração e a condição do ventilador.
3. Verificar a tensão de alimentação e o equilíbrio entre fases com instrumento adequado, por profissional habilitado em eletricidade (NR-10).
4. Verificar a lubrificação dos mancais, pois atrito excessivo também gera calor.

## Ações corretivas típicas
- Limpeza das aletas e desobstrução da ventilação.
- Correção da causa de sobrecarga ou de desequilíbrio de tensão.
- Reposição de lubrificante conforme o plano de manutenção.

## Escalonamento
Temperatura acima da faixa nominal de forma sustentada, ou combinada com aumento de corrente, deve ser comunicada ao responsável pela manutenção elétrica. A decisão de desligar o motor cabe ao profissional responsável, considerando a criticidade do ativo e o processo.
