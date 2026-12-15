


from fastapi import APIRouter

router = APIRouter()

# Never cleared, so everything added stays in memory (the "leak")
_leaked = []


@router.get("/leak")
def leak(mb: int = 1):
    _leaked.append("x" * (mb * 1024 * 1024))
    return {"leaked_chunks": len(_leaked), "approx_total_mb": len(_leaked) * mb}


