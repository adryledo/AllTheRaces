from enum import IntEnum

class Sport(IntEnum):
    UNKNOWN = 0
    RUNNING = 1
    SWIMMING = 2
    CYCLING = 3
    WALKING = 4
    OCR = 5
    TRAIL_RUNNING = 6
    TRIATHLON_DUATHLON = 7
    PADDLE_SURF = 8
    HYBRID = 9

class CcNorteSportEnum(IntEnum):
    ATLETISMO = 1
    NATACION = 4
    BTT = 25
    ANDAINA = 7
    OBSTACULOS = 11
    TRAIL_RUNNING = 9
    OTROS = 27
    TRIATLON_DUATLON = 3
    HIBRIDAS = 33
    
class Crono4SportsSportEnum(IntEnum):
    RUNNING_OCR = 1
    NATACION = 2
    CICLISMO = 4
    TRIATLON_DUATLON = 5
    PADDLE_SURF = 6