"""Public teMatDb viewer. Run with streamlit run main.py from this directory."""

import numpy as np
import pandas as pd
import streamlit as st
from matplotlib import pyplot as plt

from library.transport import load_material
from library.tematdb_util import draw_mat_teps, make_doi_url
from library.draw_ZT_errors_with_mat import draw_mat_ZT_errors, draw_ZT_error_correlation, draw3QQ
from tabs import tab_contents_teMatDb, tab_contents_theory, tab_contents_link, tab_contents_about


@st.cache_data(show_spinner=False)
def load_csv(path):
    options = {"float_precision": "round_trip"} if int(pd.__version__.split(".")[0]) < 3 else {}
    return pd.read_csv(path, **options)


st.set_page_config(page_title="teMatDb v1.1.6")

st.title("teMatDb")
st.subheader(":blue[t]hermo:blue[e]lectric :blue[Mat]erial :blue[D]ata:blue[b]ase")
st.markdown("""
            - A curated high-quality thermoelectric material database, teMatDb (ver1.1.6)
            - That can be used for data analytics, machine learning and AI
            """)


tab_1_tep, tab_2_scZT, tab_teMatDb, tab_theory, tab_link, tab_about = st.tabs(["Material Property",
                                                 "Data Self-Consistency",
                                                 "teMatDb272",
                                                 "Theory",
                                                 "Link",
                                                 "About"])

with tab_theory:    # Regarding theory
    tab_contents_theory.show_theory()
    tab_contents_theory.show_reference()

with tab_link:     # Regarding link
    tab_contents_link.show_main_link_hub()
    tab_contents_link.show_link()
    tab_contents_link.show_QR_code()

with tab_about:       # Regarding KERI Info
    tab_contents_about.show_me()
    tab_contents_about.show_map_and_collaboration()
    tab_contents_about.show_about()

with tab_teMatDb:
    tab_contents_teMatDb.show_report_teMatDb272()
    tab_contents_teMatDb.show_dataDistribution()


## db info
dbname = 'tematdb'
dbversion = "v1.1.6"

## DIR setting
DIR_10_tematdb_converted_to_csv  =  "data_100_tematdb_csv_converted/"
DIR_30_tematdb_extTEP_csv        =  "data_300_tematdb_extTEP_csv/"
DIR_40_tematdb_ZT_error          =  "data_400_tematdb_ZT_error/"

file_tematdb_metadata   =   "_tematdb_v1.1.6_metadata-20250514.csv"
file_tematdb_db_csv         =  DIR_10_tematdb_converted_to_csv + "tematdb_v1.1.6_completeTEPset.csv"
file_tematdb_db_extZT_csv   =  DIR_30_tematdb_extTEP_csv       + "tematdb_v1.1.6_extendedZTset_dT2K.csv"
file_tematdb_error_csv      =  DIR_40_tematdb_ZT_error         + "ZT_error_table_dropna.csv"

df_tematdb_meta             = load_csv(file_tematdb_metadata)
df_tematdb_csv              = load_csv(file_tematdb_db_csv)
df_tematdb_extended_csv     = load_csv( file_tematdb_db_extZT_csv )
df_tematdb_ZTerr            = load_csv( file_tematdb_error_csv )


# Only teMatDb is available in the viewer. The radio group is a static legend.
# No other dataset can be selected through widget state, a password, or a URL.
db_mode = "teMatDb"
with st.sidebar:
    st.subheader(":red[Select TE Mat. DB]")
    st.radio(
        "Select :red[Thermoelectric DB] :",
        ["teMatDb", "teMatDb_expt (disabled)", "Starrydata2 (disabled)"],
        index=0, disabled=True, label_visibility="collapsed",
    )

    df_db_meta = df_tematdb_meta
    df_db_meta.index = list(df_db_meta.sample_id.copy())

    df_db_csv = df_tematdb_csv

    df_db_extended_csv = df_tematdb_extended_csv.copy()
    df_db_extended_csv = df_db_extended_csv[ df_db_extended_csv.is_Temp_in_autoTcTh_range ]
    df_db_extended_csv = df_db_extended_csv[ df_db_extended_csv.is_Temp_in_ZT_author_declared ]

    err_cols = ['sample_id','JOURNAL', 'YEAR',
           'Corresponding_author_main', 'Corresponding_author_institute',
           'figure_number_of_targetZT',
           'label_of_targetZT_in_figure', 'figure_label_description',]
    df_db_error0 = df_tematdb_ZTerr
    df_db_error = pd.merge( df_db_error0, df_db_meta[err_cols], on='sample_id', how='left')
    df_db_error.index = list(df_db_error.sample_id.copy())

    ## choose sampleid
    st.subheader(":red[Select sample_id]")
    option_sample_id = list(df_db_meta['sample_id'].unique())
    sample_id = st.selectbox('Select or type sample_id:',
        option_sample_id, index=42,  ## default sample_id == 43, BST-Ag from KERI
        label_visibility="collapsed")

    df_db_meta_sample_id = df_db_meta[ df_db_meta['sample_id'] == sample_id]
    DOI = df_db_meta_sample_id.DOI.iloc[0]
    DOIaddress = make_doi_url(DOI)
    link_DOI = '[DOI: {}]({})'.format(DOI,DOIaddress)
    st.markdown(link_DOI, unsafe_allow_html=True)
    st.code(DOIaddress)

    corrauthor     = df_db_meta_sample_id.Corresponding_author_main.iloc[0]
    corrinstitute  = df_db_meta_sample_id.Corresponding_author_institute.iloc[0]
    # st.markdown("First Author: :red[need to update]")
    st.markdown("Correspondence: {}".format(corrauthor))
    st.markdown("Institute: {}".format(corrinstitute))

    mat = load_material(df_tematdb_csv, sample_id)
    TF_mat_complete = mat is not None
    label_db = "DB: {}".format(db_mode)
    label_sample_id = "sample_id: {}".format(sample_id)
    label_DOI = '[DOI: {}]'.format(DOI)

    st.subheader(":red[Data Filter]")

    with st.form("Data Error Filter Criteria"):
        st.markdown("Inconsistent TEP data with respect to ZT will be filtered out. (Min. value: 0.02)")
        cri_cols = ['d_avgZT',
                    'd_peakZT',
                    'errdZT_Linf', 'errdZT_L2',
                    'errdZT_Linf_over_avg_ZT_ofTEPEval',
                    'errdZT_Linf_over_peak_ZT_ofTEPEval'
                    ]
        cri_vals_def = [0.10, 0.10, 0.10, 0.10, 0.20, 0.20]
        cri_vals0 = st.number_input('Crit0: (Avg ZT) err. {} > N'.format(cri_cols[0]),
                                      min_value = 0.02, value=cri_vals_def[0],step=0.05)
        cri_vals1 = st.number_input('Crit1: (Peak ZT) err: {} > N'.format(cri_cols[1]),
                                      min_value = 0.02, value=cri_vals_def[1],step=0.05)
        cri_vals2 = st.number_input('Crit2: Max (ZT err): {} > N'.format(cri_cols[2]),
                                      min_value = 0.02, value=cri_vals_def[2],step=0.05)
        cri_vals3 = st.number_input('Crit3: L2 (ZT err, std): {} > N'.format(cri_cols[3]),
                                      min_value = 0.02, value=cri_vals_def[3],step=0.05)
        cri_vals4 = st.number_input('Crit4: Max (ZT err)/(avg ZT): {} > N'.format(cri_cols[4]),
                                      min_value = 0.02, value=cri_vals_def[4],step=0.05)
        cri_vals5 = st.number_input('Crit5: Max (ZT err)/(peak ZT): {} > N'.format(cri_cols[5]),
                                      min_value = 0.02, value=cri_vals_def[5],step=0.05)

        st.form_submit_button("Submit Criterias.")
        # Streamlit keeps the last submitted widget values on sample changes.
        cri_vals = [round(value, 2) for value in
                    (cri_vals0, cri_vals1, cri_vals2, cri_vals3, cri_vals4, cri_vals5)]
        cri_string = "Cri.=" + "-".join(f"{value:.2f}" for value in cri_vals)

## Material data for given sampleid
with tab_1_tep:
    ## Read mat, TEP
    # st.header("[db_mode  = :blue[{}]]".format(db_mode) )
    st.header(":blue[I. DB MetaData Table]")
    with st.expander("See material metadata:", expanded=True):
        st.write(df_db_meta)

    st.header(":blue[II. Material Data] ")
    st.subheader(":red[[db_mode  = :blue[{}]]]".format(db_mode) + ":red[[sample_id = :blue[{}]]]".format( sample_id))

    st.subheader(":red[Material Summary]")
    st.markdown(link_DOI, unsafe_allow_html=True)

    colnames = ['sample_id', 'DOI', 'JOURNAL', 'YEAR',
                'GROUP', 'BASEMAT','Composition_by_element', 'Composition_detailed',
                'mat_dimension(bulk, film, 1D, 2D)', 'SC/PC', 'Reaction', 'Milling',
                'SINTERING', 'PostProcessing']
    for colname in colnames:
        st.markdown("{}: :blue[{}]".format(colname, df_db_meta_sample_id[colname].iloc[0]))
    st.markdown('TF_mat_complete: :blue[{}]'.format(TF_mat_complete) )

    st.subheader(":red[Material Information]")
    st.write(df_db_meta_sample_id)


    ## print material(mat) tep
    st.subheader(":red[Transport Properties] (Table)")
    df_db_csv_sample_id = df_db_csv.loc[df_db_csv["sample_id"] == sample_id].copy()
    df_db_csv_sample_id["tepvalue"] = df_db_csv_sample_id["tepvalue"].map("{:.6e}".format)
    if not TF_mat_complete:
        st.write(':red[TEP is invalid because TEP set is incomplete..]')
    if TF_mat_complete:
        with st.expander("See rawdata of material TEPs:"):
            # Display the measured values without the processing flags.
            st.write(df_db_csv_sample_id[["sample_id", "tepname", "Temperature", "tepvalue", "unit",
                                          "autoTc", "autoTh", "dbname", "dbversion", "update"]])

    ## draw material(mat) tep
    st.subheader(":red[Transport Properties] (interpolated) (Figure)")
    if not TF_mat_complete:
        st.write(':red[TEP is invalid because TEP set is incomplete..]')
    if TF_mat_complete:
        fig1, fig2 = draw_mat_teps(mat,
                                   label_db=label_db,
                                   label_sample_id=label_sample_id,
                                   label_DOI=label_DOI
                                   )
        with st.expander("See TEP curves:", expanded=True):
            st.pyplot(fig1)
            plt.close(fig1)
            st.caption("Figure. Thermoelectric Properties of :blue[sample_id={}] in :blue[{}].".format(sample_id,db_mode))
        with st.expander("See rho, PF, RK, Lorenz curves:", expanded=True):
            st.pyplot(fig2)
            plt.close(fig2)
            st.caption("Figure. Extended Thermoelectric Properties of :blue[sample_id={}] in :blue[{}].".format(sample_id,db_mode))
        with st.expander("See Interpolation schemes:", expanded=False):
            ZT_raw   = np.array( mat.ZT.raw_data() ).T
            autoTc = mat.min_raw_T
            autoTh = mat.max_raw_T
            TcZT = min(ZT_raw[0])
            ThZT = max(ZT_raw[0])
            TcTEPZT = max(autoTc, TcZT,1)
            ThTEPZT = min(autoTh, ThZT)
            st.markdown(":blue[TEP interpolation interval (Tc, Th) = ({:6.2f} K, {:6.2f} K)]  \n".format(autoTc,autoTh) \
                        + ":red[ZT interpolation interval (Tc, Th) = ({:6.2f} K, {:6.2f} K)]  \n".format(TcZT,ThZT) \
                        + ":green[Overlap of TEP and ZT interpolation interval (Tc, Th) = ({:6.2f} K, {:6.2f} K)]".format(TcTEPZT,ThTEPZT))


    ## Digitized data quality using error analysis
    st.header(":blue[III. ZT Self-consistency Analyzer]")
    st.subheader(":red[[db_mode  = :blue[{}]]]".format(db_mode) + ":red[[sample_id = :blue[{}]]]".format( sample_id))
    st.subheader(":red[Material Error (or Noise) Statistics]")
    if not TF_mat_complete:
        st.write(':red[TEP is invalid because TEP set is incomplete..]')
    if TF_mat_complete:

        df_db_error_sample_id = df_db_error.loc[df_db_error['sample_id'] == sample_id]
        if df_db_error_sample_id.empty:
            st.info("No error report is available for this sample.")
        else:
            st.write(df_db_error_sample_id)

            if ( np.abs( df_db_error_sample_id.d_peakZT.iloc[0] ) > 0.1 ):
                st.markdown("**:red[Warning: peak ZT mismatch is larger than 0.1]**")
            else:
                st.markdown("**:blue[Self-consistent: peak ZT mismatch is smaller than, 0.1]**")
            st.markdown(":red[peak_ZT_ofRawFig (reported ZT from published figure data): peak_ZT_ofRawFig = {:6.2f}]".format(df_db_error_sample_id.peak_ZT_ofRawFig.iloc[0]))
            st.markdown(":red[peak_ZT_ofTEPEval (recalc ZT from TEPs): peak_ZT_ofTEPEval = {:6.2f}]".format(df_db_error_sample_id.peak_ZT_ofTEPEval.iloc[0]))

            if ( np.abs( df_db_error_sample_id.d_avgZT.iloc[0] ) > 0.1 ):
                st.markdown("**:red[Warning: average ZT mismatch is larger than 0.1]**")
            else:
                st.markdown("**:blue[Self-consistent: average ZT mismatch is smaller than, 0.1]**")
            st.markdown(":red[avg_ZT_ofRawFig (reported ZT from published figure data): avg-ZT raw = {:6.2f}]".format(df_db_error_sample_id.avg_ZT_ofRawFig.iloc[0]))
            st.markdown(":red[avg_ZT_ofTEPEval avg-ZT reevaulated (recalc ZT from TEPs): avg-ZT TEP = {:6.2f}]".format(df_db_error_sample_id.avg_ZT_ofTEPEval.iloc[0]))

            with st.expander("How are the ZT errors defined?", expanded=False):
                st.latex(r"\Delta ZT(T) = ZT_{\mathrm{reported}}(T) - \frac{\alpha(T)^2 T}{\rho(T)\kappa(T)}")
            fig3 = draw_mat_ZT_errors(mat, label_db=label_db, label_sample_id=label_sample_id, label_DOI=label_DOI)
            st.pyplot(fig3)
            plt.close(fig3)
            st.caption("Figure. ZT error analysis of :blue[sample_id={}] in :blue[{}].".format(sample_id,db_mode))

    st.header(":gray[IV. Material Performance (deactivated)]")
    st.markdown(":gray[Device performance simulation is currently unavailable in the public version of teMatDb.]")


with tab_2_scZT:

    st.header(":blue[DataFrame for Error Table]")

    # st.write(df_db_error)
    st.dataframe(df_db_error)

    st.header(":blue[Error Analysis based on ZT self-consistency]")
    # with st.expander("See analysis:", expanded=True):
        # cri_cols = ['davgZT', 'dpeakZT','Linf']
        # cri_vals = [0.10, 0.10, 0.10]


    df_db_error_criteria_list = []
    error_criteria_list = []
    sample_id_list_df_db_error_criteria = []
    df4_db_error_filtered = df_db_error.copy()

    for cri_col, cri_val in zip(cri_cols, cri_vals):
        error_criteria = np.abs( df_db_error[cri_col] ) > cri_val
        error_criteria_list.append(error_criteria.copy())
        df_db_error_criteria = df_db_error[ error_criteria ].copy()
        df_db_error_criteria = df_db_error_criteria.sort_values(by=cri_col, ascending=False)
        df_db_error_criteria = df_db_error_criteria.set_index('sample_id', drop=False)

        df4_db_error_filtered = df4_db_error_filtered[ np.abs( df4_db_error_filtered[cri_col] ) <= cri_val ].copy()


        cri_str = ":red[Noisy samples: {} > {:.2f}]".format(cri_col, cri_val)
        st.subheader(cri_str)
        st.markdown("There are :red[{}] noisy-cases.".format(len(df_db_error_criteria)) )
        with st.expander("See error table for this criteria:", expanded=False):

            st.write(df_db_error_criteria)
            df_db_error_criteria_list.append(df_db_error_criteria)
            sample_id_list = df_db_error_criteria['sample_id'].unique().tolist()
            st.write(sample_id_list)
            sample_id_list_df_db_error_criteria = sample_id_list_df_db_error_criteria + sample_id_list
        del df_db_error_criteria


    st.header(":blue[DB Before Filtering]")
    num_sample_ids_before_filtering = len( df_db_error[ df_db_error.TF_mat_complete ==True ].sample_id.unique() )
    st.markdown("There are :blue[{}] sampleids.".format(num_sample_ids_before_filtering))
    with st.expander("See plots:", expanded=False):
        df1 = df_db_extended_csv
        df2 = df_db_error
        st.subheader(":red[ZT Error Correlation]")
        draw_ZT_error_correlation(df2, key_prefix="before")

    st.subheader(":red[QQ analysis]")
    label_db_qq = "{} {} ({}) having {} samples".format(label_db, dbversion,
                                                          "no filtering", df1.sample_id.nunique() )
    fig_before_filter = draw3QQ(df1,df2,label_db_qq, label_sample_id, label_DOI)
    st.pyplot(fig_before_filter)
    plt.close(fig_before_filter)


    st.header(":blue[DB After Filtering]")
    df4_db_error_filtered['notNoisy'] = True
    df3_df_db_extended_csv_filtered = pd.merge( df_db_extended_csv, df4_db_error_filtered[['sample_id','notNoisy']], on='sample_id', how='left')
    df3_df_db_extended_csv_filtered = df3_df_db_extended_csv_filtered[ df3_df_db_extended_csv_filtered.notNoisy == True ].copy()
    df3, df4 = df3_df_db_extended_csv_filtered, df4_db_error_filtered

    num_sampleids_after_filtering = len( df4[ df4.notNoisy ] )
    # num_sampleids_after_filtering = len( df4[ df4.TF_mat_complete ].sample_id.unique()
    st.markdown("There are :blue[{}] sample_ids.".format(num_sampleids_after_filtering))
    if len(df4) < 2 or df3.empty:
        st.info("Select less restrictive filters to compare two or more samples.")
        st.stop()
    with st.expander("See plots:", expanded=False):
        st.subheader(":red[ZT Error Correlation]")
        draw_ZT_error_correlation(df4, key_prefix="after")
    st.subheader(":red[QQ analysis]")
    # label_db_qq = "{} ({}: {})".format(label_db,"Sc-ZT filtering",cri_vals)


    label_db_qq2 = "{} {} ({}, {}) having {} samples".format(label_db, dbversion,
                                                          "Sc-ZT filtered",
                                                          cri_string,
                                                          df3.sample_id.nunique() )
    fig_after_filter = draw3QQ(df3,df4,label_db_qq2, label_sample_id, label_DOI)
    st.pyplot(fig_after_filter)
    plt.close(fig_after_filter)
