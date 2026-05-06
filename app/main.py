import asyncio
import calendar
from dataclasses import dataclass
from datetime import date
from typing import Optional, Set, Tuple

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

BOT_TOKEN = '8233000743:AAH16qeOVoEHhaSIftPv1basLO2EmKSKpgM'
router = Router()

BOOKED_DATES: Set[str] = {
    #2026-03-05
}

@dataclass(frozen=True)
class CalState:
    year: int
    month: int
    

def month_title(year: int, month:int) -> str:
    return f'{calendar.month_name[month]} {year}'

def clamp_year_month(year: int, month: int) -> CalState:
    y, m = year, month
    while m < 1:
        m += 12
        y -= 1
    while m > 12:
        m -= 12
        y += 1
    return CalState(y, m)

def prev_month(year: int, month: int) -> CalState:
    return clamp_year_month(year, month - 1)

def next_month(year: int, month: int) -> CalState:
    return clamp_year_month(year, month + 1)

def iso_date_str(y: int, m: int, d: int) -> str:
    return date(y, m, d).isoformat()



def build_calendar_keyboard(year: int, month: int) -> Tuple[str, InlineKeyboardBuilder]:
    
    cal = calendar.Calendar(firstweekday=0)
    today = date.today()
    
    b = InlineKeyboardBuilder()
    
    p = prev_month(year, month)
    n = next_month(year, month)
    
    b.row(
        InlineKeyboardButton(text='<<', callback_data=f'cal:nav:{p.year}:{p.month}'),
        InlineKeyboardButton(text=month_title(year, month), callback_data=f'cal:nav:{year}:{month}'),
        InlineKeyboardButton(text='>>', callback_data=f'cal:nav:{n.year}:{n.month}'),
    )
    
    weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    b.row(*[InlineKeyboardButton(text=w, callback_data='cal:noop') for w in weekdays])

    for week in cal.monthdatescalendar(year, month):
        row_btns = []
        for day in week:
            if day.month != month:
                row_btns.append(InlineKeyboardButton(text=' ', callback_data='cal:noop'))
                continue
        d = day
        
        booked = d.isoformat() in BOOKED_DATES
        label = f'{day}{"~" if booked else ""}'
        if d < today:
            row_btns.append(InlineKeyboardButton(text=label, callback_data='cal:noop'))
        else:
            row_btns.append(
                InlineKeyboardButton(
                    text=label,
                    callback_data=f'cal:day:{year}:{month}:{day}',
                )
            )
    b.row(*row_btns)
    
    caption = 'Выберите дату. ~ означает что есть запись'
    return caption, b
    
@router.message(CommandStart())
async def start(message: Message):
    now = date.today()
    caption, kb = build_calendar_keyboard(now.year, now.month)
    await message.answer(caption, reply_markup=kb.as_markup())
        
        
async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)
    
if __name__ == '__main__':
    asyncio.run(main())
