import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from sqlalchemy.orm import Session
import os

from .config import settings
from .database import SessionLocal
from .models.candidate import Candidate
from .agents.interview_agent import InterviewSession
from .agents.orchestrator import process_candidate
from .services.email_service import send_confirmation_email

# Initialize bot only if token is provided
bot = None
dp = None
storage = None

if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_BOT_TOKEN != "":
    try:
        bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
    except Exception as e:
        print(f"Warning: Could not initialize Telegram bot: {e}")
        bot = None
        dp = None

# Interview sessions storage (in production, use Redis or database)
interview_sessions = {}


class InterviewStates(StatesGroup):
    choosing_role = State()
    uploading_resume = State()
    answering_questions = State()


# Available job positions
JOB_POSITIONS = [
    "Python Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Data Scientist",
    "DevOps Engineer",
    "Other"
]


@dp.message(Command("start")) if dp else lambda: None
async def cmd_start(message: types.Message, state: FSMContext):
    """Handle /start command"""
    # Create keyboard with job positions
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=pos)] for pos in JOB_POSITIONS
        ],
        resize_keyboard=True
    )
    
    await message.answer(
        "👋 Добро пожаловать в AI HR Recruiter!\n\n"
        "Я помогу вам пройти первичное собеседование.\n"
        "Выберите вакансию, на которую вы хотите подать заявку:",
        reply_markup=keyboard
    )
    await state.set_state(InterviewStates.choosing_role)


@dp.message(InterviewStates.choosing_role)
async def role_chosen(message: types.Message, state: FSMContext):
    """Handle role selection"""
    role = message.text
    
    if role == "Other":
        await message.answer(
            "Введите название вакансии:",
            reply_markup=ReplyKeyboardRemove()
        )
        return
    
    await state.update_data(role=role)
    
    # Create candidate in database
    db: Session = SessionLocal()
    try:
        candidate = Candidate(
            telegram_id=str(message.from_user.id),
            name=message.from_user.full_name,
            role_applied=role,
            status="new"
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
        
        await state.update_data(candidate_id=candidate.id)
    finally:
        db.close()
    
    await message.answer(
        f"Отлично! Вы подаете заявку на позицию: {role}\n\n"
        "Пожалуйста, отправьте ваше резюме (PDF или DOCX файл).\n"
        "Если у вас нет резюме, отправьте /skip, чтобы продолжить без него.",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(InterviewStates.uploading_resume)


@dp.message(InterviewStates.uploading_resume, F.document)
async def resume_uploaded(message: types.Message, state: FSMContext):
    """Handle resume upload"""
    document = message.document
    
    # Check file type
    if not (document.file_name.endswith('.pdf') or 
            document.file_name.endswith('.docx') or 
            document.file_name.endswith('.doc')):
        await message.answer(
            "❌ Пожалуйста, отправьте файл в формате PDF или DOCX."
        )
        return
    
    # Check file size (max 10MB)
    if document.file_size > 10 * 1024 * 1024:
        await message.answer(
            "❌ Файл слишком большой. Максимальный размер: 10 МБ."
        )
        return
    
    # Download file
    file = await bot.get_file(document.file_id)
    file_bytes = await bot.download_file(file.file_path)
    
    # Store resume data
    file_type = 'pdf' if document.file_name.endswith('.pdf') else 'docx'
    await state.update_data(
        resume_bytes=file_bytes.read(),
        resume_type=file_type,
        resume_filename=document.file_name
    )
    
    await message.answer(
        "✅ Резюме получено!\n\n"
        "Теперь я задам вам несколько вопросов для оценки ваших навыков и опыта.\n"
        "Готовы начать? Отправьте /begin"
    )


@dp.message(InterviewStates.uploading_resume, Command("skip"))
async def skip_resume(message: types.Message, state: FSMContext):
    """Skip resume upload"""
    await message.answer(
        "Хорошо, продолжим без резюме.\n\n"
        "Я задам вам несколько вопросов для оценки ваших навыков.\n"
        "Готовы начать? Отправьте /begin"
    )
    await state.update_data(resume_bytes=None, resume_type=None)


@dp.message(Command("begin"))
async def begin_interview(message: types.Message, state: FSMContext):
    """Start the interview"""
    data = await state.get_data()
    role = data.get("role", "Unknown Position")
    
    # Create interview session
    session = InterviewSession(role=role)
    interview_sessions[message.from_user.id] = session
    
    # Get first question
    question = await session.get_next_question()
    
    await message.answer(
        f"📝 Интервью началось!\n\n"
        f"Вопрос 1/{session.max_questions}:\n"
        f"{question}"
    )
    await state.set_state(InterviewStates.answering_questions)


@dp.message(InterviewStates.answering_questions)
async def handle_answer(message: types.Message, state: FSMContext):
    """Handle candidate's answers"""
    user_id = message.from_user.id
    
    if user_id not in interview_sessions:
        await message.answer(
            "Сессия интервью не найдена. Пожалуйста, начните заново с /start"
        )
        return
    
    session = interview_sessions[user_id]
    
    # Get the last question from transcript or generate a default
    if session.transcript:
        last_question = session.transcript[-1]["q"]
    else:
        last_question = "Tell me about yourself"
    
    # Add answer
    await session.add_answer(last_question, message.text)
    
    # Check if interview is complete
    if session.questions_asked >= session.max_questions:
        await message.answer(
            "✅ Интервью завершено! Спасибо за ваши ответы.\n\n"
            "Я обрабатываю ваши данные с помощью AI...\n"
            "Это может занять несколько минут."
        )
        
        # Process candidate
        data = await state.get_data()
        candidate_id = data.get("candidate_id")
        
        if candidate_id:
            await process_candidate_data(message, state, session, candidate_id)
        
        # Clean up
        del interview_sessions[user_id]
        await state.clear()
    else:
        # Get next question
        question = await session.get_next_question()
        await message.answer(
            f"Вопрос {session.questions_asked}/{session.max_questions}:\n"
            f"{question}"
        )


async def process_candidate_data(
    message: types.Message,
    state: FSMContext,
    session: InterviewSession,
    candidate_id: int
):
    """Process candidate data through AI pipeline"""
    try:
        data = await state.get_data()
        resume_bytes = data.get("resume_bytes")
        resume_type = data.get("resume_type")
        
        # Generate interview summary
        interview_data = await session.generate_summary()
        
        # Get database session
        db: Session = SessionLocal()
        
        try:
            if resume_bytes and resume_type:
                # Process through orchestrator
                result = await process_candidate(
                    candidate_id=candidate_id,
                    resume_bytes=resume_bytes,
                    resume_type=resume_type,
                    interview_data=interview_data,
                    db=db
                )
                
                await message.answer(
                    "✅ Обработка завершена!\n\n"
                    "Ваша заявка отправлена HR-специалисту.\n"
                    "Мы свяжемся с вами в течение 3 рабочих дней.\n\n"
                    "Спасибо за участие!"
                )
            else:
                # Save only interview data
                candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
                if candidate:
                    candidate.interview_json = interview_data
                    candidate.status = "screening"
                    db.commit()
                
                await message.answer(
                    "✅ Ваши ответы сохранены!\n\n"
                    "Заявка отправлена HR-специалисту.\n"
                    "Мы свяжемся с вами в течение 3 рабочих дней."
                )
        finally:
            db.close()
    except Exception as e:
        await message.answer(
            f"❌ Произошла ошибка при обработке данных.\n"
            f"Пожалуйста, попробуйте позже или свяжитесь с нами напрямую.\n\n"
            f"Ошибка: {str(e)[:100]}"
        )


async def run_bot():
    """Run the Telegram bot"""
    if not bot or not dp:
        print("Telegram bot not configured (missing TELEGRAM_BOT_TOKEN). Skipping...")
        # Keep alive without doing anything
        import asyncio
        while True:
            await asyncio.sleep(3600)
        return
    
    print("Starting Telegram bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run_bot())
