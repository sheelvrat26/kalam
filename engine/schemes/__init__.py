from engine.schemes.pm_kisan import PMKisan
from engine.schemes.mgnrega import MGNREGA
from engine.schemes.pmjay import PMJAY
from engine.schemes.pmay_urban import PMAYUrban
from engine.schemes.pmuy import PMUY
from engine.schemes.pmjdy import PMJDY
from engine.schemes.apy import APY
from engine.schemes.pmsby import PMSBY
from engine.schemes.pmjjby import PMJJBY
from engine.schemes.ssy import SSY
from engine.schemes.pmmvy import PMMVY
from engine.schemes.nsap import IGNOAPS, IGNWPS, IGNDPS, NFBS
from engine.schemes.pm_vishwakarma import PMVishwakarma
from engine.schemes.pm_svanidhi import PMSVANidhi
from engine.schemes.samagra_shiksha import SamagraShiksha

ALL_SCHEMES = [
    PMKisan(),
    MGNREGA(),
    PMJAY(),
    PMAYUrban(),
    PMUY(),
    PMJDY(),
    APY(),
    PMSBY(),
    PMJJBY(),
    SSY(),
    PMMVY(),
    IGNOAPS(),
    IGNWPS(),
    IGNDPS(),
    NFBS(),
    PMVishwakarma(),
    PMSVANidhi(),
    SamagraShiksha(),
]
