from pathlib import Path

import metasyn as ms
from ibridges import IrodsPath
from ibridges.authenticate import non_interactive_auth
from metasyn.builder import MetaFrameBuilder
from metasyn.privacy import BasicPrivacy
from metasyncontrib.disclosure import DisclosurePrivacy

from src.utils import (
    add_descriptions,
    clean_dirs,
    get_common_builder,
    read_metadata,
    read_youth_csv,
    write_builder,
)

# Paths
# METADATA_PATH = "~/../metadata/YOUth_baby_en_kind-metadata.csv"
METADATA_PATH = Path("raw_data", "metadata", "YOUth_baby_en_kind-metadata.csv")
CSV_OUTFOLDER = Path("output", "csv")
GMF_OUTFOLDER = Path("output", "gmf")


def main():
    # Reset out paths
    clean_dirs(CSV_OUTFOLDER, GMF_OUTFOLDER)

    # First, we read the metadata
    # NB: encoding of this file is CP850(?)
    # read metadata
    print("Reading metadata")
    if isinstance(METADATA_PATH, str):
        with non_interactive_auth() as session:
            metadata = read_metadata(IrodsPath(session, METADATA_PATH))
    else:
        metadata = read_metadata(METADATA_PATH)

    # privacy stuff
    priv_loose = BasicPrivacy()
    priv_strict = DisclosurePrivacy(partition_size=11)

    # Most common metadata-like columns do not need to be privacy-constrained
    subj_dist = ms.distribution.UniqueRegexDistribution(r"B[0-9]{5}")

    vs_common = {
        "FilledFormID": {"unique": True},
        "SubjectNo": {"distribution": subj_dist},
    }
    privacy_loose_col = ["StudyName", "SiteName", "VisitName", "VisitSchedule", "VisitScheduleInst",
                         "FormSchedule", "FormScheduleInst", "FormVarname", "VersionNumber", "FormStatus",
                         "ffSDVStatus", "ffIsLocked"]
    for name in privacy_loose_col:
        vs_common[name] = {"privacy": priv_loose}

    # Let's go synthesize things!

    ### CECPAQ_2 ###
    dname = "CECPAQ_2"
    builder = get_common_builder(dname, vs_common, metadata, privacy=priv_strict)
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)
    # return
    ### M_DEMOGRAFY_1 ###
    dname = "M_DEMOGRAFY_1"
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)

    # custom varspec stuff
    dist = ms.distribution.PoissonDistribution(1.2)
    for i_living in range(4, 11):
        prop_missing = min(0.999, 1.0 - (i_living+1)/1000)
        col_name = f"LIVING_TOGETHER_{i_living}_AANTAL"
        builder[col_name].distribution = dist
        builder[col_name].prop_missing = prop_missing
    
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)

    ### P_DEMOGRAFY_1 ###
    dname = "P_DEMOGRAFY_1"
    # df, fmt = read_youth_csv(dname, metadata)
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)

    ### P_LIFSTYLE_1_MED_STOREY ###
    dname = "P_LIFSTYLE_1_MED_STOREY"
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)

    ### P_LIFSTYLE_1_MEDICATIONY ###
    dname = "P_LIFSTYLE_1_MEDICATIONY"
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)

    ### P_LIFSTYLE_1 ###
    dname = "P_LIFSTYLE_1"
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)
    builder["SMOKING_Y1_SIGAR_AMOUNT"].privacy = priv_loose
    builder["SMOKING_Y1_OTH_AMOUNT"].privacy = priv_loose
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)

    ### Q_1 ###
    dname = "Q_1"
    builder = get_common_builder(dname, vs_common, metadata, priv_strict)
    write_builder(builder, dname, metadata, GMF_OUTFOLDER, CSV_OUTFOLDER)


if __name__ == "__main__":
    main()
