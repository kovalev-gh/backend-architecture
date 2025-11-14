from fastapi import APIRouter
'''
from app.domain.users.auth.views import router as auth_router
from app.domain.users.registration.views import router as registration_router
from app.domain.users.profile.views import router as profile_router
from app.domain.users.management.views import router as management_router
from app.domain.users.permissions.services import router as permissions_router
from app.domain.users.staff.views import router as staff_router
'''
router = APIRouter()
'''
router.include_router(auth_router, prefix="/auth", tags=["Auth"])
router.include_router(registration_router, prefix="/registration", tags=["Registration"])
router.include_router(profile_router, prefix="/profile", tags=["Profile"])
router.include_router(management_router, prefix="/management", tags=["Management"])
router.include_router(permissions_router, prefix="/permissions", tags=["Permissions"])
router.include_router(staff_router, prefix="/staff", tags=["Staff"])
'''
