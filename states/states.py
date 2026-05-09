from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    waiting_for_contact = State()
    waiting_for_role = State()
    waiting_for_role_change = State()
    waiting_for_gender = State()
    waiting_for_passenger_location = State()
    waiting_for_driver_phone = State()
    waiting_for_driver_car_type = State()
    waiting_for_driver_plate = State()
    waiting_for_driver_photo = State()


class TripCreationStates(StatesGroup):
    waiting_for_direction = State()
    waiting_for_date = State()
    waiting_for_time = State()
    waiting_for_car_type = State()
    waiting_for_seats = State()
    waiting_for_price = State()
    waiting_for_comment = State()
    confirming = State()


class SearchStates(StatesGroup):
    waiting_for_direction = State()
