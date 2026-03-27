import discord
from discord.ext import commands
from google import genai
import asyncio

# ==========================================
# 1. CONFIGURACIÓN (RELLENA TUS LLAVES)
# ==========================================
TOKEN_DISCORD = "MTQ4NzE3MTA4MDA5NDQ4NjU1OA.GoWNYK.89qW-BYusggQj4p8ll67ZQB9yigSHxbZwFjuVA"
CLAVE_IA = "AIzaSyCpifNZ-4NUbV3LROyQz6k1eW1m7kiEcTE"

# Configurar el cliente de IA
client_ai = genai.Client(api_key=CLAVE_IA)

# Permisos de Discord
intents = discord.Intents.default()
intents.message_content = True 
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# ==========================================
# 2. EVENTOS DE INICIO
# ==========================================
@bot.event
async def on_ready():
    print(f'------------------------------------')
    print(f'✅ BOT ONLINE: {bot.user.name}')
    print(f'🤖 Modelo IA: gemini-2.0-flash')
    print(f'------------------------------------')

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    # Esto imprime en tu consola lo que la gente escribe
    print(f"📩 [{message.author}]: {message.content}")
    await bot.process_commands(message)

# ==========================================
# 3. COMANDO DE IA (CON MANEJO DE ERRORES)
# ==========================================

@bot.command()
async def ia(ctx, *, consulta: str):
    """Pregunta a la IA: !ia [tu duda]"""
    
    # Indicador de "Escribiendo..." en Discord
    async with ctx.typing():
        try:
            # Llamada a la IA
            response = client_ai.models.generate_content(
                model="gemini-2.0-flash", 
                contents=consulta
            )
            
            # Limitar respuesta a 2000 caracteres (límite de Discord)
            respuesta_texto = response.text
            if len(respuesta_texto) > 2000:
                respuesta_texto = respuesta_texto[:1990] + "..."
            
            await ctx.reply(respuesta_texto)
            
        except Exception as e:
            # Manejo específico del error de cuota (429)
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                await ctx.reply("⚠️ **¡Límite alcanzado!** Google me ha pedido un respiro. Espera unos 30 segundos e intenta de nuevo.")
            elif "404" in str(e):
                await ctx.reply("❌ Error: No se encuentra el modelo de IA. Revisa el nombre en el código.")
            else:
                print(f"❌ Error interno: {e}")
                await ctx.reply(f"Hubo un problema técnico: `{str(e)[:100]}`")

# ==========================================
# 4. OTROS COMANDOS ÚTILES
# ==========================================

@bot.command()
async def limpiar(ctx, cantidad: int = 5):
    """Borra mensajes del chat: !limpiar 10"""
    if ctx.author.guild_permissions.manage_messages:
        await ctx.channel.purge(limit=cantidad + 1)
        await ctx.send(f"🧹 He limpiado {cantidad} mensajes.", delete_after=5)
    else:
        await ctx.send("No tienes permisos para borrar mensajes.")

@bot.command()
async def ping(ctx):
    """Comprueba si el bot está vivo"""
    await ctx.send(f'🏓 ¡Pong! Latencia: {round(bot.latency * 1000)}ms')

# ==========================================
# 5. EJECUCIÓN
# ==========================================
bot.run(TOKEN_DISCORD)