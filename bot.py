import os
import asyncio
import subprocess
from aiogram import Bot, Dispatcher, F, types
from aiogram.types import FSInputFile

API_TOKEN = 'YOUR_BOT_TOKEN'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


@dp.message(F.text == "/start")
async def start_cmd(message: types.Message):
    await message.answer(
        "Hi! Send me an mp3 audio file (less than 20MB) and I'll split it into vocals and instrumentals.")


@dp.message(F.audio | F.document)
async def handle_audio(message: types.Message):
    audio_obj = message.audio or message.document

    if audio_obj.file_size and audio_obj.file_size > 20 * 1024 * 1024:
        await message.answer(
            "⚠️ The file size is too large! Telegram bots can only download files up to 20MB.")
        return

    msg = await message.answer("File received. Downloading...")

    file = await bot.get_file(audio_obj.file_id)
    input_path = "input_song.mp3"
    await bot.download_file(file.file_path, input_path)

    await msg.edit_text("Audio is being extracted (Demucs AI)... Please wait.")

    output_dir = "separated"
    cmd = f"demucs --two-stems=vocals --mp3 -n htdemucs -o {output_dir} {input_path}"

    process = await asyncio.create_subprocess_shell(cmd)
    await process.communicate()

    base_name = os.path.splitext(input_path)[0]
    vocals_path = os.path.join(output_dir, "htdemucs", base_name, "vocals.mp3")
    no_vocals_path = os.path.join(output_dir, "htdemucs", base_name, "no_vocals.mp3")

    if os.path.exists(vocals_path) and os.path.exists(no_vocals_path):
        await msg.edit_text("Ready! Sending files...")
        await message.answer_audio(FSInputFile(vocals_path), caption="🎤 Vocal")
        await message.answer_audio(FSInputFile(no_vocals_path), caption="🎸 Instrumental (Minus)")
    else:
        await msg.edit_text("An error occurred. Audio could not be separated.")


async def main():
    await dp.start_polling(bot)



if __name__ == "__main__":
    asyncio.run(main())