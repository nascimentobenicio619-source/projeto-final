import discord
from discord.ext import commands

# Configuração do bot
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


# Banco de perguntas
# Formato: pergunta, alternativas, resposta correta, pontos

perguntas = {
    "Fácil": [
        ("Qual é o maior planeta do Sistema Solar?",
         ["Terra", "Júpiter", "Marte", "Vênus"], 1, 1),

        ("Quantos lados tem um hexágono?",
         ["4", "5", "6", "8"], 2, 1),

        ("Qual animal é conhecido como rei da selva?",
         ["Leão", "Tigre", "Elefante", "Lobo"], 0, 1),

        ("Qual é a capital do Brasil?",
         ["São Paulo", "Brasília", "Rio de Janeiro", "Salvador"], 1, 1),

        ("Quantos minutos tem uma hora?",
         ["30", "45", "60", "100"], 2, 1)
    ],

    "Médio": [
        ("Quem pintou a Mona Lisa?",
         ["Van Gogh", "Picasso", "Leonardo da Vinci", "Michelangelo"], 2, 2),

        ("Qual elemento é representado por Au?",
         ["Prata", "Ouro", "Ferro", "Cobre"], 1, 2),

        ("Em qual continente fica o Egito?",
         ["Ásia", "Europa", "África", "Oceania"], 2, 2),

        ("Qual é o maior oceano?",
         ["Atlântico", "Índico", "Ártico", "Pacífico"], 3, 2),

        ("Quem escreveu Dom Casmurro?",
         ["Machado de Assis", "José de Alencar",
          "Clarice Lispector", "Carlos Drummond"], 0, 2)
    ],

    "Difícil": [
        ("Qual foi o primeiro elemento químico produzido artificialmente?",
         ["Urânio", "Tecnécio", "Plutônio", "Rádio"], 1, 3),

        ("Qual é a camada mais interna da Terra?",
         ["Crosta", "Manto", "Núcleo interno", "Núcleo externo"], 2, 3),

        ("Em que ano caiu o Império Romano do Ocidente?",
         ["476", "395", "1453", "509"], 0, 3),

        ("Quem formulou o Último Teorema de seu nome?",
         ["Isaac Newton", "Pitágoras", "Pierre de Fermat", "Euler"], 2, 3),

        ("Qual país possui mais fusos horários?",
         ["Rússia", "França", "China", "Estados Unidos"], 1, 3)
    ],

    "Impossível": [
        ("Qual é o único número primo par?",
         ["0", "1", "2", "4"], 2, 5),

        ("Qual processo permite às plantas produzir alimento?",
         ["Respiração", "Fotossíntese", "Fermentação", "Digestão"], 1, 5),

        ("Qual civilização construiu Machu Picchu?",
         ["Maia", "Asteca", "Inca", "Egípcia"], 2, 5),

        ("Qual planeta gira praticamente deitado?",
         ["Marte", "Urano", "Saturno", "Netuno"], 1, 5),

        ("Qual metal é líquido em temperatura ambiente?",
         ["Ferro", "Mercúrio", "Alumínio", "Ouro"], 1, 5)
    ]
}


# Pontuação dos jogadores
placar = {}


# Envia a próxima pergunta
async def proxima_pergunta(canal, jogador, nivel, numero):

    if numero >= len(perguntas[nivel]):
        await canal.send(
            f"Quiz finalizado!\n"
            f"Pontuação final: {placar[jogador]} pontos!"
        )
        return

    pergunta, alternativas, correta, pontos = perguntas[nivel][numero]

    embed = discord.Embed(
        title=f"Pergunta {numero + 1}/5 - {nivel}",
        description=pergunta,
        color=discord.Color.green()
    )

    for letra, alternativa in enumerate(alternativas):
        embed.add_field(
            name=["A", "B", "C", "D"][letra],
            value=alternativa,
            inline=True
        )

    await canal.send(
        embed=embed,
        view=Alternativas(jogador, nivel, numero)
    )


# Botões das respostas
class Alternativas(discord.ui.View):

    def __init__(self, jogador, nivel, numero):
        super().__init__(timeout=120)

        self.jogador = jogador
        self.nivel = nivel
        self.numero = numero

        for letra, nome in enumerate(["A", "B", "C", "D"]):
            botao = discord.ui.Button(
                label=nome,
                style=discord.ButtonStyle.primary
            )

            botao.callback = self.criar_callback(letra)
            self.add_item(botao)

    def criar_callback(self, escolha):

        async def callback(interaction):

            if interaction.user.id != self.jogador:
                await interaction.response.send_message(
                    "Essa pergunta não é sua!",
                    ephemeral=True
                )
                return

            pergunta = perguntas[self.nivel][self.numero]
            correta = pergunta[2]
            pontos = pergunta[3]

            if escolha == correta:
                placar[self.jogador] += pontos
                mensagem = f"Correto! Você ganhou {pontos} pontos!"
            else:
                letra_correta = ["A", "B", "C", "D"][correta]
                mensagem = (
                    f"Resposta incorreta! "
                    f"A resposta certa era {letra_correta}."
                )

            await interaction.response.edit_message(
                content=mensagem,
                embed=None,
                view=None
            )

            await proxima_pergunta(
                interaction.channel,
                self.jogador,
                self.nivel,
                self.numero + 1
            )

        return callback


# Menu de dificuldades
class Niveis(discord.ui.View):

    def _init_(self):
        super()._init_(timeout=120)

    @discord.ui.button(
        label="Fácil",
        style=discord.ButtonStyle.success
    )
    async def facil(self, interaction, button):
        await self.iniciar(interaction, "Fácil")

    @discord.ui.button(
        label="Médio",
        style=discord.ButtonStyle.primary
    )
    async def medio(self, interaction, button):
        await self.iniciar(interaction, "Médio")

    @discord.ui.button(
        label="Difícil",
        style=discord.ButtonStyle.danger
    )
    async def dificil(self, interaction, button):
        await self.iniciar(interaction, "Difícil")

    @discord.ui.button(
        label="Impossível",
        style=discord.ButtonStyle.secondary
    )
    async def impossivel(self, interaction, button):
        await self.iniciar(interaction, "Impossível")

    async def iniciar(self, interaction, nivel):

        jogador = interaction.user.id

        placar[jogador] = 0

        await interaction.response.send_message(
            f"Você escolheu o nível {nivel}!",
            ephemeral=True
        )

        await proxima_pergunta(
            interaction.channel,
            jogador,
            nivel,
            0
        )


# Comando para iniciar o quiz
@bot.command()
async def quiz(ctx):

    embed = discord.Embed(
        title="Quiz de Conhecimentos Gerais!",
        description="Escolha um nível para começar:",
        color=discord.Color.purple()
    )

    await ctx.send(
        embed=embed,
        view=Niveis()
    )


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


bot.run(
    ""
)
