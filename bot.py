import discord
from discord.ext import commands
import random

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Lista de perguntas
perguntas = [
    {
        "pergunta": "Qual é o maior clube de futebol do Brasil?",
        "resposta": "Flamengo"
    },
    {
        "pergunta": (
            "Em qual anime o protagonista quer se tornar o rei dos piratas?"
        ),
        "resposta": "One Piece"
    },
    {
        "pergunta": "Qual jogo tem os personagens Mario e Luigi?",
        "resposta": "Super Mario"
    }
]

pontuacoes = {}


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")


@bot.command()
async def quiz(ctx):
    pergunta_sorteada = random.choice(perguntas)
    await ctx.send(
        pergunta_sorteada["pergunta"]
    )

    def verificar_resposta(mensagem):
        return (
            mensagem.author == ctx.author
            and mensagem.channel == ctx.channel
        )

    msg = await bot.wait_for(
        "message",
        check=verificar_resposta
    )

    if msg.content.lower() == pergunta_sorteada["resposta"].lower():
        await ctx.send("Resposta certa! +1 ponto")
        pontuacoes[ctx.author.id] = pontuacoes.get(ctx.author.id, 0) + 1
    else:
        await ctx.send(
            f" Errado! A resposta certa era: {pergunta_sorteada['resposta']}"
        )


@bot.command()
async def pontos(ctx):
    pontos = pontuacoes.get(ctx.author.id, 0)
    await ctx.send(f"Você tem {pontos} ponto(s)!")

bot.run("SEU_TOKEN_AQUI")
