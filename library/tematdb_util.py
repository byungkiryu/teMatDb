# -*- coding: utf-8 -*-
"""
Created on Thu Mar 30 17:24:07 2023

@author: cta4r

This is the program to visualize 

"""


import math
import numpy as np
from matplotlib import pyplot as plt


def make_doi_url(doi):
    if isinstance(doi, str):
        if doi.startswith("http"):
            return doi
        else:
            return "https://doi.org/" + doi
    return ""

def draw_mat_teps(mat, label_db="", label_sample_id="", label_DOI=""):

    figsize = (8,8)
    fig1, axs1  = plt.subplots(2,2, figsize=figsize)
    fig2, axs2  = plt.subplots(2,2, figsize=figsize)
    (ax1, ax2), (ax3, ax4) = axs1
    (ax5, ax6), (ax7, ax8) = axs2
    fig1.subplots_adjust(wspace=0.1, hspace=0.3)
    fig2.subplots_adjust(wspace=0.1, hspace=0.3)
    
    suptitle = "{} {} {}".format(label_db, label_sample_id, label_DOI)
    fig1.suptitle(suptitle)
    fig2.suptitle(suptitle)

    alpha_raw   = np.array( mat.Seebeck.raw_data() ).T
    rho_raw     = np.array( mat.elec_resi.raw_data() ).T    
    kappa_raw   = np.array( mat.thrm_cond.raw_data() ).T
    ZT_raw      = np.array( mat.ZT.raw_data() ).T

    sigma_raw   = rho_raw.copy()
    sigma_raw[1] = (1/rho_raw[1]).copy()
    
    autoTc = mat.min_raw_T
    autoTh = mat.max_raw_T    
    Ts_TEP, Ts_ZT, Ts_TEPZT = get_Ts_TEPZT(mat)
    TcZT, ThZT = min(Ts_ZT), max(Ts_ZT)
    TcTEP, ThTEP = min(Ts_TEP), max(Ts_TEP)
    TcTEPZT, ThTEPZT = min(Ts_TEPZT), max(Ts_TEPZT)
    


    Ts = Ts_TEPZT
    alpha = mat.Seebeck(Ts)
    rho   = mat.elec_resi(Ts)
    sigma = 1/rho
    kappa = mat.thrm_cond(Ts)
    
    RK = rho*kappa
    Lo = 2.44*1e-8
    Lorenz = RK/Ts
    

    def draws_interp_raw():
        ax.scatter( X_raw, Y_raw, label="TEP digitized \n from figure",color='C0')
        ax.plot( Ts, tep_interp, linewidth=10, alpha=0.35,label="TEP interpolated",color='C0')
        ax.set_title(tep_title)
        # ax.legend()
    def draws_interp_ZT():
        ax.scatter( X_raw, Y_raw, label="$ZT$ from figure",color='C1')
        ax.plot( Ts, tep_interp, linewidth=10, alpha=0.35,label="$ZT$ calculated \n from TEP interpolated",color='C2')
        ax.set_title(tep_title)

    def draws_interp_only():
        # ax.scatter( X_raw, Y_raw, label="raw")
        ax.plot( Ts, tep_interp, linewidth=10, alpha=0.35,label="TEP interpolated",color='C2')
        ax.set_title(tep_title)
        # ax.legend()        
    
    ax = ax1
    tep_title = r'Electrical Conductivity: $\sigma$'
    tep_array_raw = sigma_raw
    tep_interp = sigma/100 /1e3
    X_raw = tep_array_raw[0]
    Y_raw = tep_array_raw[1]  /100 /1e3
    draws_interp_raw()
    ax.set_ylabel(r"$\sigma$ [$10^3$ $S \cdot cm^{-1}$]")
    

    ax = ax2
    tep_title = r'Seebeck Coefficient: $\alpha$'
    tep_array_raw = alpha_raw
    tep_interp = alpha*1e3
    X_raw = tep_array_raw[0]
    Y_raw = tep_array_raw[1]*1e3
    draws_interp_raw()
    ax.set_ylabel(r"$\alpha$ [$mV \cdot K^{-1}$]")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")

    ax = ax3
    tep_title = r'Thermal Conductivity: $\kappa$'
    tep_array_raw = kappa_raw
    tep_interp = kappa    
    X_raw = tep_array_raw[0]
    Y_raw = tep_array_raw[1]  
    draws_interp_raw()
    ax.set_ylabel(r"$\kappa$ [$W \cdot m^{-1} \cdot K^{-1}$]")
    
    ax = ax4
    tep_title = r'Figure of Merit: $ZT$'
    tep_array_raw = ZT_raw
    tep_interp = alpha*alpha/rho/kappa*Ts
    X_raw = tep_array_raw[0]
    Y_raw = tep_array_raw[1]  
    draws_interp_ZT()
    ax.set_ylabel(r"$ZT$ [1]")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    
    
    ax = ax5
    tep_title = r'Electrical Resistivity: $\rho$'
    tep_array_raw = rho_raw
    tep_interp = rho *1e5
    X_raw = tep_array_raw[0]
    Y_raw = tep_array_raw[1] *1e5
    draws_interp_raw()
    ax.set_ylabel(r"$\rho$ [$10^{-3}$ $\Omega \cdot cm$]")

    ax = ax6
    tep_title = r'Power Factor (PF): $\alpha^2 \sigma$'
    # tep_array_raw = kappa_raw
    tep_interp = alpha*alpha/rho *1e3
    # X_raw = tep_array_raw[0]
    # Y_raw = tep_array_raw[1]*1e3  
    draws_interp_only()
    ax.set_ylabel(r"$\alpha^2 \sigma$ [$mW \cdot m^{-1} \cdot K^{-2}$]")
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    
    ax = ax7 
    tep_title = r'RK: $\rho \kappa$'
    # tep_array_raw = kappa_raw
    tep_interp = RK
    # X_raw = tep_array_raw[0]
    # Y_raw = tep_array_raw[1]  
    draws_interp_only()
    ax.set_ylabel(r'$\rho \kappa$ [$W \cdot \Omega \cdot K^{-1}$]')

    ax = ax8
    tep_title = r'Lorenz number: $L = \rho \kappa_{\rm tot}  T^{-1}$'
    # tep_array_raw = kappa_raw
    tep_interp = Lorenz *1e8
    # X_raw = tep_array_raw[0]
    # Y_raw = tep_array_raw[1]  *1e8
    draws_interp_only()
    ax.set_ylabel(r'$L$ [$10^{-8}$ $W \cdot \Omega \cdot K^{-2}]$')
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    
    
    TcLowerP = min(TcZT, TcTEP, TcTEPZT)
    ThHigherP = max(ThZT, ThTEP, ThTEPZT)    
    TcLower  = math.floor( TcLowerP/100 - 0.50) * 100 - 50
    ThHigher = math.ceil( ThHigherP/100 + 0.50) * 100 + 50
    
    for ax in [ax1,ax2,ax3,ax4,ax5,ax6,ax7,ax8]:
        ax.set_xlim(TcLower,ThHigher)
        ax.set_xlabel(r"Temperature [$K$]")  
        ax.xaxis.set_ticks_position('both')
        ax.yaxis.set_ticks_position('both')
        ax.xaxis.set_tick_params(which='both', direction='in')
        ax.yaxis.set_tick_params(which='both', direction='in')
        ax.legend()
    return fig1, fig2

def err_norm_calc(err, n_norm):
    abserr = np.abs(err)
    nsq_err = 1
    for i in range(n_norm):
        nsq_err= nsq_err * abserr
    mean_nsq_err = np.mean(nsq_err)
    root_mean_nsq_err = mean_nsq_err**(1/n_norm)
    # print(n_norm,root_mean_nsq_err)
    return root_mean_nsq_err

def err_norm_calc2(err, n_norm):
    # abserr = np.abs(err)
    nsq_err = 1
    for i in range(n_norm):
        nsq_err= nsq_err * err
    mean_nsq_err = np.mean(nsq_err)
    if (mean_nsq_err>0):
        root_mean_nsq_err = mean_nsq_err**(1/n_norm)
    else:
        root_mean_nsq_err = -( (-mean_nsq_err)**(1/n_norm) )
    # print(n_norm,root_mean_nsq_err)
    return root_mean_nsq_err

def get_Ts_TEPZT(mat):
    ZT_raw   = np.array( mat.ZT.raw_data() ).T
    
    autoTc = mat.min_raw_T
    autoTh = mat.max_raw_T    
    TcZT = min(ZT_raw[0])
    ThZT = max(ZT_raw[0])    
    TcTEPZT = max(autoTc, TcZT,1)
    ThTEPZT = min(autoTh, ThZT)

    def generate_Trange(Tmin,Tmax):        
        if (Tmin > Tmax):
            Tmin, Tmax = Tmax, Tmin
        Tceil = math.ceil(Tmax)
        Tfloor = math.floor(Tmin)
        if (Tfloor <1):
            Tfloor=1            
        Ts = np.arange( Tfloor, Tceil+1 )
        return Ts
    
    ## T range setting
    Ts_TEP   = generate_Trange(autoTc, autoTh)
    Ts_ZT    = generate_Trange(TcZT, ThZT )    
    Ts_TEPZT = generate_Trange(TcTEPZT, ThTEPZT)

    return Ts_TEP, Ts_ZT, Ts_TEPZT

def get_ZTs_interp(mat, Ts_TEPZT):
    alpha_interp = mat.Seebeck(Ts_TEPZT)
    rho_interp   = mat.elec_resi(Ts_TEPZT)
    kappa_interp = mat.thrm_cond(Ts_TEPZT)    
    ZT_TEP_on_Ts_TEPZT    = alpha_interp*alpha_interp/rho_interp/kappa_interp*Ts_TEPZT
    ZT_raw_on_Ts_TEPZT    = mat.ZT(Ts_TEPZT)   
    return ZT_raw_on_Ts_TEPZT, ZT_TEP_on_Ts_TEPZT

def get_Zs_interp(mat, Ts_TEPZT):
    alpha_interp = mat.Seebeck(Ts_TEPZT)
    rho_interp   = mat.elec_resi(Ts_TEPZT)
    kappa_interp = mat.thrm_cond(Ts_TEPZT)    
    Z_TEP_on_Ts_TEPZT    = alpha_interp*alpha_interp/rho_interp/kappa_interp
    Z_raw_on_Ts_TEPZT    = mat.ZT(Ts_TEPZT) / Ts_TEPZT   
    return Z_raw_on_Ts_TEPZT, Z_TEP_on_Ts_TEPZT
