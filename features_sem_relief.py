import os
import numpy as np
import pandas as pd
import csv
import scipy.stats as stats
from scipy.signal import welch, find_peaks, hilbert
import math
import itertools
import warnings
warnings.filterwarnings("ignore")

# Caminhos
pasta_dados = os.path.join(os.getcwd(), 'dados_convertidos_csv')
pasta_features = os.path.join(os.getcwd(), 'features_extraidas')
pasta_segmentos = os.path.join(pasta_features, 'features_por_segmento')
os.makedirs(pasta_features, exist_ok=True)
os.makedirs(pasta_segmentos, exist_ok=True)

def ler_dados_arquivo(caminho_arquivo):
    """Lê dados de arquivos CSV"""
    dados = []
    
    # Tenta diferentes delimitadores e encodings
    delimitadores = [';', ',', '\t']
    encodings = ['utf-8', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        for delimitador in delimitadores:
            try:
                with open(caminho_arquivo, 'r', encoding=encoding) as f:
                    # Lê as primeiras linhas para detectar o formato
                    primeiras_linhas = []
                    for i, linha in enumerate(f):
                        if i < 5:  # Lê as primeiras 5 linhas
                            primeiras_linhas.append(linha.strip())
                        else:
                            break
                    
                    # Volta ao início do arquivo
                    f.seek(0)
                    
                    # Tenta detectar se há cabeçalho
                    tem_cabecalho = False
                    if primeiras_linhas:
                        primeira_linha = primeiras_linhas[0].split(delimitador)
                        # Se a primeira linha contém texto não numérico, é cabeçalho
                        try:
                            float(primeira_linha[0].replace(',', '.'))
                        except ValueError:
                            tem_cabecalho = True
                    
                    reader = csv.reader(f, delimiter=delimitador)
                    
                    if tem_cabecalho:
                        next(reader, None)  # Pula o cabeçalho
                    
                    for linha in reader:
                        if len(linha) >= 1:  # Pelo menos uma coluna
                            # Tenta diferentes colunas para encontrar dados numéricos
                            for coluna in linha:
                                try:
                                    # Remove espaços e substitui vírgula por ponto
                                    valor_str = coluna.strip().replace(',', '.')
                                    valor = float(valor_str)
                                    dados.append(valor)
                                    break  # Se encontrou um valor válido, para de procurar
                                except ValueError:
                                    continue
                    
                    if len(dados) > 0:
                        return dados
                    else:
                        dados = []  # Reseta para tentar próximo delimitador
                        
            except Exception as e:
                continue  # Tenta próximo delimitador/encoding
    
    # Se nenhum delimitador funcionou, tenta ler como texto simples
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            for linha in f:
                linha = linha.strip()
                if linha:
                    try:
                        valor = float(linha.replace(',', '.'))
                        dados.append(valor)
                    except ValueError:
                        continue
    except Exception as e:
        print(f"Erro ao ler arquivo como texto simples: {e}")
        
    return dados

def calcular_features_completas(dados):
    """Calcula as 169 features autênticas (123 tempo + 46 frequência) baseadas no artigo Sensors 2024, 24, 5400"""
    dados = np.array(dados)
    N = len(dados)
    if N < 3:
        dados = np.zeros(3)
        N = 3
        
    features = {}
    
    # Pre-computations
    mean_val = np.mean(dados)
    var_val = np.var(dados)
    std_val = np.std(dados)
    rms_val = np.sqrt(np.mean(dados**2))
    max_val = np.max(dados)
    min_val = np.min(dados)
    max_abs = np.max(np.abs(dados))
    mean_abs = np.mean(np.abs(dados))
    
    # Safe denominators
    std_s = std_val if std_val != 0 else 1e-10
    rms_s = rms_val if rms_val != 0 else 1e-10
    mean_s = mean_val if mean_val != 0 else 1e-10
    m_abs_s = mean_abs if mean_abs != 0 else 1e-10
    max_abs_s = max_abs if max_abs != 0 else 1e-10
    
    # --- TEMPO (T1 a T14) ---
    features['T1_Mean'] = mean_val
    features['T2_Variance'] = var_val
    features['T3_STD'] = std_val
    features['T4_RMS'] = rms_val
    features['T5_Max'] = max_val
    features['T6_Kurtosis'] = float(stats.kurtosis(dados, fisher=False))
    features['T7_Skewness'] = float(stats.skew(dados))
    
    # T8_EO: Energy Operator
    eo_vals = dados[1:-1]**2 - dados[:-2]*dados[2:]
    eo_mean = np.mean(eo_vals)
    eo_num = np.sum((eo_vals - eo_mean)**4)
    eo_den = (np.sum((eo_vals - eo_mean)**2))**2
    features['T8_EO'] = eo_num / (eo_den + 1e-10)
    
    features['T9_Mean_Abs'] = mean_abs
    
    # T10_SRAV
    srav = (np.mean(np.sqrt(np.abs(dados))))**2
    features['T10_SRAV'] = srav
    srav_s = srav if srav != 0 else 1e-10
    
    features['T11_SF'] = rms_val / m_abs_s
    features['T12_IF'] = max_val / m_abs_s
    features['T13_CF'] = max_val / rms_s
    features['T14_CLF'] = max_val / srav_s
    
    # --- TEMPO (T15 a T20) ---
    features['T15_CPT1'] = np.sum(np.log(np.abs(dados) + 1)) / (N * np.log(std_val + 1) + 1e-10)
    features['T16_CPT2'] = np.sum(np.exp(np.clip(dados, -700, 700))) / (N * np.exp(np.clip(std_val, -700, 700)) + 1e-10)
    features['T17_CPT3'] = np.sum(np.sqrt(np.abs(dados))) / (N * var_val + 1e-10)
    features['T18_MSE'] = np.mean((dados - mean_val)**2)
    features['T19_LLR'] = np.sum(np.log(np.abs(dados) + 1)) / (np.log(std_val + 1e-10) + 1e-10)
    features['T20_SDIF'] = std_val / m_abs_s
    
    # --- TEMPO (T21 a T40) ---
    features['T21_FIFTHM'] = np.mean((dados - mean_val)**5)
    features['T22_SIXTHM'] = np.mean((dados - mean_val)**6)
    features['T23_NM5'] = features['T21_FIFTHM'] / (std_s**5)
    features['T24_KTHCM'] = np.mean((dados - mean_val)**3)
    
    features['T25_PI'] = max_val / mean_s
    features['T26_MI'] = max_val / (srav_s + 1e-10)
    features['T27_MDR'] = mean_val / std_s
    features['T28_DVARV'] = np.sum(np.diff(dados)**2) / max(N-2, 1)
    features['T29_Min'] = min_val
    features['T30_Peak'] = 0.5 * (max_val - min_val)
    features['T31_P2P'] = max_val - min_val
    
    hist_lb = min_val - 0.5 * (max_val - min_val) / max(N-1, 1)
    hist_ub = max_val + 0.5 * (max_val - min_val) / max(N-1, 1)
    features['T32_Hist_LB'] = hist_lb
    features['T33_Hist_UB'] = hist_ub
    
    features['T34_LF'] = max_abs / srav_s
    features['T35_NNNL'] = np.log(std_s / rms_s)
    features['T36_WI'] = rms_val / mean_s
    
    # Entropias
    hist_p, _ = np.histogram(dados, bins='auto', density=True)
    hist_p = hist_p[hist_p > 0]
    features['T37_Shannon_Entropy'] = -np.sum(hist_p * np.log2(hist_p))
    features['T38_LEE'] = np.sum(np.log(dados**2 + 1e-10))
    p_thresh = 0.2
    features['T39_Threshold_Entropy'] = np.sum(np.abs(dados) > p_thresh)
    features['T40_Sure_Entropy'] = N - np.sum(np.abs(dados) <= p_thresh) + np.sum(np.minimum(dados**2, p_thresh**2))
    
    # --- TEMPO (T41 a T66) ---
    features['T41_Norm_Entropy'] = np.sum(np.abs(dados)**p_thresh)
    
    dx = np.diff(dados)
    sign_changes = np.diff(np.sign(dx))
    features['T42_SSC'] = np.sum(np.abs(sign_changes) == 2)
    features['T43_ZC'] = np.sum(np.diff(np.sign(dados)) != 0)
    
    features['T44_Wilson_Amplitude'] = np.sum(np.abs(dx) >= p_thresh)
    features['T45_MYOP'] = np.sum(np.abs(dados) >= p_thresh) / N
    features['T46_Wavelength'] = np.sum(np.abs(dx))
    features['T47_Log_Detector'] = np.exp(np.mean(np.log(np.abs(dados) + 1e-10)))
    features['T48_MA'] = np.sum(np.abs(dx))
    features['T49_Energy'] = np.sum(dados**2)
    features['T50_Integrated_Signal'] = np.sum(np.abs(dados))
    
    weights1 = np.ones(N) * 0.5
    weights1[int(0.25*N):int(0.75*N)] = 1
    features['T51_MMAV1'] = np.mean(weights1 * np.abs(dados))
    
    weights2 = np.zeros(N)
    for i in range(N):
        if int(0.25*N) <= i <= int(0.75*N):
            weights2[i] = 1
        elif i < int(0.25*N):
            weights2[i] = 4 * i / max(N, 1)
        else:
            weights2[i] = 4 * (i - N) / max(N, 1)
    features['T52_MMAV2'] = np.mean(np.abs(dados) * weights2)
    features['T53_MAVSLP'] = features['T51_MMAV1'] - features['T52_MMAV2']
    features['T54_DRMS'] = rms_val - (np.sqrt(np.mean(dados[:-1]**2)) if N>1 else rms_val)
    features['T55_RSSQ'] = np.sqrt(np.sum(dados**2))
    features['T56_WSSRA'] = np.mean(np.sqrt(np.abs(dados)))
    features['T57_LogRMS'] = np.log(rms_s)
    features['T58_CVS'] = np.sum(dados**2) / max(N-1, 1)
    features['T59_AAC'] = np.sum(np.abs(dx)) / max(N-1, 1)
    
    # T60_WNLL: Weibull Negative Log-Likelihood (simplificado para estabilidade numérica)
    eta = mean_abs if mean_abs > 1e-10 else 1e-10
    shape_k = 2.0  # Parâmetro de forma padrão Weibull
    abs_dados = np.abs(dados) + 1e-10
    t60_val = -np.sum(np.log(shape_k / eta) + (shape_k - 1) * np.log(abs_dados / eta) - (abs_dados / eta)**shape_k)
    features['T60_WNLL'] = float(np.clip(t60_val, -1e15, 1e15))
    
    features['T61_V_ORDER3'] = np.cbrt(np.mean(np.abs(dados)**3))
    features['T62_MFL'] = np.log10(np.sqrt(np.sum(dx**2)) + 1e-10)
    features['T63_DASDV'] = np.sqrt(np.sum(dx**2) / max(N-1, 1))
    features['T64_TM'] = np.mean(dados**3)
    features['T65_ACF'] = np.sum(dados[1:] * dados[:-1]) / max(N-1, 1)
    features['T66_ADF'] = 1 / (std_s * np.sqrt(2*np.pi)) * np.exp(-0.5 * ((features['T31_P2P'])/(std_s))**2)

    # --- TEMPO (T67 a T86) ---
    rot_thresh = 0.7 * max_val
    features['T67_NROT'] = np.sum(dados > rot_thresh) / N
    features['T68_SOP'] = np.sum(np.abs(dx)) / max(N-1, 1)
    features['T69_meanWavelength'] = (2 * np.pi * mean_val) / (features['T68_SOP'] + 1e-10)
    
    picos_idx, _ = find_peaks(dados)
    vales_idx, _ = find_peaks(-dados)
    
    if len(picos_idx) > 1:
        features['T70_MSBP'] = np.mean(np.diff(picos_idx))
    else:
        features['T70_MSBP'] = 0
        
    rpi_mean = np.mean(dados[picos_idx]) if len(picos_idx) > 0 else 0
    rvi_mean = np.mean(dados[vales_idx]) if len(vales_idx) > 0 else 0
    
    features['T71_NRZDIN'] = (np.sum(dados[picos_idx]) - rvi_mean) / (2 * N) if len(picos_idx)>0 else 0
    features['T72_Rpm'] = np.sum(dados[picos_idx]) / N if len(picos_idx)>0 else 0
    features['T73_Rvm'] = np.sum(dados[vales_idx]) / N if len(vales_idx)>0 else 0
    
    if len(picos_idx) >= 3 and len(vales_idx) >= 3:
        r3z = dados[picos_idx[2]] - dados[vales_idx[2]]
        features['T74_RHZ'] = r3z / N
    else:
        features['T74_RHZ'] = 0
        
    features['T75_NPP'] = len(picos_idx)
    
    crossings = np.where(np.diff(np.sign(dados - mean_val)))[0]
    features['T76_Sm'] = np.mean(np.diff(crossings)) if len(crossings) > 1 else 0
    features['T77_PC'] = 1 / (features['T76_Sm'] + 1e-10)
    features['T78_PSF'] = min_val / max_abs_s
    features['T79_RLP'] = np.mean(np.sqrt(dx**2 + 1))
    
    if N > 2:
        features['T80_Rp'] = np.sum(2*dados[1:-1] - dados[:-2] - dados[2:]) / (max(N-2, 1) * N**2)
    else:
        features['T80_Rp'] = 0
        
    features['T81_SFP'] = mean_val / (features['T76_Sm'] + 1e-10)
    theta_m = np.mean(dx)
    features['T82_SlopeRMS'] = 2 * np.sqrt((1/(max(N-1, 1))) * np.sum((dx - theta_m)**2))
    features['T83_SMR'] = np.mean(np.arctan(dx))
    
    inflections = np.sum(np.diff(np.sign(np.diff(dx))) != 0) if N > 2 else 0
    features['T84_Mean_Inflection'] = inflections / N
    features['T85_NRZISO'] = (np.sum(dados[picos_idx]) - rvi_mean) / N if len(picos_idx)>0 else 0
    features['T86_WF'] = np.sum(np.sqrt(dx**2 + 1) * 2) / (mean_s * max(N-1, 1))

    # --- TEMPO (T87 a T107) tsfresh ---
    lag = 1
    if N > lag:
        num_agga = np.sum((dados[:-lag] - mean_val) * (dados[lag:] - mean_val))
        den_agga = (N - lag) * var_val
        features['T87_AGGA'] = num_agga / (den_agga + 1e-10)
    else:
        features['T87_AGGA'] = 0
        
    if N > 2*lag:
        features['T88_C3'] = np.sum(dados[2*lag:] * dados[lag:-lag] * dados[:-2*lag]) / (N - 2*lag)
    else:
        features['T88_C3'] = 0
        
    features['T89_CAM'] = np.sum(dados > mean_val)
    features['T90_CBM'] = np.sum(dados < mean_val)
    features['T91_FLOM'] = np.argmax(dados) / N
    features['T92_FLOMIN'] = np.argmin(dados) / N
    
    uniques, counts = np.unique(dados, return_counts=True)
    features['T93_HD'] = 1 if len(uniques) != N else 0
    features['T94_HDMAX'] = 1 if np.sum(dados == max_val) >= 2 else 0
    features['T95_HDMIN'] = 1 if np.sum(dados == min_val) >= 2 else 0
    features['T96_LSD'] = 1 if std_val > 0.2 * (max_val - min_val) else 0
    
    features['T97_LLOM'] = (N - 1 - np.argmax(dados[::-1])) / N
    features['T98_LLOMIN'] = (N - 1 - np.argmin(dados[::-1])) / N
    
    above = dados > mean_val
    below = dados < mean_val
    features['T99_LSAM'] = max((sum(1 for _ in g) for k, g in itertools.groupby(above) if k), default=0)
    features['T100_LSBM'] = max((sum(1 for _ in g) for k, g in itertools.groupby(below) if k), default=0)
    
    if N > 2:
        features['T101_MSDC'] = np.mean(0.5 * (dados[2:] - 2*dados[1:-1] + dados[:-2]))
    else:
        features['T101_MSDC'] = 0
        
    recurring_vals = counts[counts > 1]
    total_recurring = np.sum(recurring_vals)
    features['T102_PRDAD'] = total_recurring / N
    features['T103_PRVAV'] = len(recurring_vals) / len(uniques) if len(uniques) > 0 else 0
    features['T104_RC'] = np.sum((dados >= (mean_val - std_val)) & (dados < (mean_val + std_val)))
    features['T105_RBRS'] = np.sum(np.abs(dados - mean_val) > std_val) / N
    features['T106_SORDP'] = np.sum(uniques[counts > 1] * counts[counts > 1])
    features['T107_SORV'] = np.sum(counts[counts > 1])

    # --- TEMPO (T108 a T123) ---
    features['T108_ffbb'] = features['T6_Kurtosis'] * features['T13_CF'] / std_s
    features['T109_Talaf'] = np.log(np.abs(features['T6_Kurtosis'] + rms_val) + 1e-10)
    features['T110_Thikat'] = np.log(np.abs(features['T6_Kurtosis']*features['T13_CF'] + rms_val*features['T30_Peak']) + 1e-10)
    features['T111_Siana'] = np.log(np.abs(features['T13_CF']*features['T6_Kurtosis'] / (features['T30_Peak']*rms_s + 1e-10)) + 1e-10)
    features['T112_Inthar'] = np.log(np.abs(features['T30_Peak']*features['T6_Kurtosis'] / (features['T13_CF']*rms_s*features['T12_IF'] + 1e-10)) + 1e-10)
    
    # Frames (Nhop = 256 or N if N is smaller)
    nhop = min(256, N)
    l_frames = N // nhop
    if l_frames > 0:
        frames = dados[:l_frames*nhop].reshape(l_frames, nhop)
        ap = np.mean(np.mean(np.abs(frames)**2, axis=1))
        env = np.sqrt(ap)
        zcrn = np.mean(np.sum(np.abs(np.diff(np.sign(frames), axis=1)) > 0, axis=1) / (2*nhop))
        tc = np.sum(np.arange(1, l_frames+1) * np.sum(np.abs(np.diff(np.sign(frames), axis=1)) > 0, axis=1)) / (np.sum(np.sum(np.abs(np.diff(np.sign(frames), axis=1)) > 0, axis=1)) + 1e-10)
    else:
        ap = np.mean(np.abs(dados)**2)
        env = np.sqrt(ap)
        zcrn = np.sum(np.abs(np.diff(np.sign(dados))) > 0) / (2*N)
        tc = 0
        
    features['T113_AP'] = ap
    features['T114_Env'] = env
    features['T115_ZCRn'] = zcrn
    features['T116_SSI'] = np.sum(np.abs(dados)**2)
    
    idx_max = np.argmax(dados)
    idx_min = np.argmin(dados)
    features['T117_LAT'] = np.log10(np.abs(idx_max - idx_min) + 1e-10)
    features['T118_TC'] = tc
    
    # HR
    ac_full = np.correlate(dados, dados, mode='full')
    ac = ac_full[len(ac_full)//2:]
    features['T119_HR'] = np.max(ac[1:]) / (ac[0] + 1e-10) if len(ac) > 1 else 0
    
    # HZCRR and LSTER
    ssi_frames = np.sum(np.abs(frames)**2, axis=1) if l_frames > 0 else np.array([features['T116_SSI']])
    hzcrr = np.mean(np.sign(ssi_frames - 1.5 * np.mean(ssi_frames)) + 1) / 2
    lster = np.mean(np.sign(0.5 * np.mean(ssi_frames) - ssi_frames) + 1) / 2
    features['T120_HZCRR'] = hzcrr
    features['T121_LSTER'] = lster
    features['T122_INDI'] = rms_val / std_s
    features['T123_ffaa'] = max_val / (std_s * features['T22_SIXTHM'] + 1e-10)

    # === FREQUÊNCIA (F1 a F46) ===
    fs = 1.0  
    # 1. FFT
    Y_vals = np.abs(np.fft.rfft(dados))
    f_vals = np.fft.rfftfreq(N, d=1/fs)
    K = len(Y_vals)
    Y_sum = np.sum(Y_vals) + 1e-10
    
    # 2. PSD
    f_psd, P_vals = welch(dados, fs=fs, nperseg=min(256, N))
    KP = len(P_vals)
    P_sum = np.sum(P_vals) + 1e-10
    
    F1 = np.sum(Y_vals) / K
    F2 = np.sum((Y_vals - F1)**2) / max(K-1, 1)
    F3 = np.sum((Y_vals - F1)**3) / (K * (np.sqrt(F2)**3 + 1e-10))
    F4 = np.sum((Y_vals - F1)**4) / (K * (F2**2 + 1e-10))
    F5 = np.sum(f_vals * Y_vals) / Y_sum
    F6 = np.sqrt(np.sum((f_vals - F5)**2 * Y_vals) / Y_sum)
    F7 = np.sqrt(np.sum(f_vals**2 * Y_vals) / Y_sum)
    
    features['F1_Mean_Freq'] = F1
    features['F2_Var_Freq'] = F2
    features['F3_Skew_Freq'] = F3
    features['F4_Kurt_Freq'] = F4
    features['F5_Central_Freq'] = F5
    features['F6_STDF'] = F6
    features['F7_RMSF'] = F7
    
    features['F8_CP1'] = np.sum((f_vals - F5)**3 * Y_vals) / (K * F6**3 + 1e-10)
    features['F9_CP2'] = F6 / (F5 + 1e-10)
    features['F10_CP3'] = np.sum(np.sqrt(np.abs(f_vals - F5)) * Y_vals) / (K * np.sqrt(F6) + 1e-10)
    features['F11_CP4'] = np.sum((f_vals - F5)**3 * Y_vals) / (K * F6**2 + 1e-10)
    features['F12_CP5'] = np.sqrt(np.sum(f_vals**4 * Y_vals) / (np.sum(f_vals**2 * Y_vals) + 1e-10))
    
    F13 = np.sum(np.arange(1, K+1) * Y_vals) / Y_sum
    F14 = np.sqrt(np.sum((np.arange(1, K+1) - F13)**2 * Y_vals) / Y_sum)
    Pn = Y_vals / Y_sum
    F15 = -np.sum(Pn[Pn > 0] * np.log2(Pn[Pn > 0]))
    
    features['F13_Spectral_Centroid'] = F13
    features['F14_Spectral_Spread'] = F14
    features['F15_Spectral_Entropy'] = F15
    
    F16 = np.sum(P_vals)
    features['F16_Total_Power'] = F16
    # F17: Frequência onde a PSD acumulada atinge 50% da potência total
    cum_psd = np.cumsum(P_vals)
    median_idx = np.searchsorted(cum_psd, 0.5 * cum_psd[-1]) if cum_psd[-1] > 0 else 0
    features['F17_Median_Freq'] = float(f_psd[min(median_idx, len(f_psd)-1)])
    features['F18_PKF'] = f_psd[np.argmax(P_vals)]
    
    F19 = np.sum(P_vals * f_psd)
    F20 = np.sum(P_vals * f_psd**2)
    F21 = np.sum(P_vals * f_psd**3)
    F22 = np.sum(P_vals * f_psd**4)
    
    features['F19_Spect_M1'] = F19
    features['F20_Spect_M2'] = F20
    features['F21_Spect_M3'] = F21
    features['F22_Spect_M4'] = F22
    
    features['F23_VCF'] = F20 / (F16 + 1e-10) - (F19 / (F16 + 1e-10))**2
    features['F24_Freq_Deform'] = np.sqrt(F20 / (F16 + 1e-10)) / (F19 / (F16 + 1e-10) + 1e-10)
    
    P_low = np.sum(P_vals[:KP//2])
    P_high = np.sum(P_vals[KP//2:])
    features['F25_FR'] = P_low / (P_high + 1e-10)
    
    # Harmônicos
    Ah = Y_vals[::2]
    fh = f_vals[::2]
    NH = len(Ah)
    sum_Ah = np.sum(Ah) + 1e-10
    
    LHSCl = np.sum(fh * Ah) / sum_Ah
    features['F26_HSC'] = LHSCl
    
    # Approx HSD, HSS, HSV for single frame (entire signal)
    SEh = np.zeros_like(Ah)
    if NH > 1:
        SEh[0] = 0.5 * (Ah[0] + Ah[1])
        if NH > 2:
            SEh[1:-1] = (Ah[:-2] + Ah[1:-1] + Ah[2:]) / 3
        SEh[-1] = 0.5 * (Ah[-2] + Ah[-1])
    else:
        SEh[0] = Ah[0] if NH > 0 else 0
        
    features['F27_HSD'] = np.sum(np.abs(np.log10(Ah + 1e-10) - np.log10(SEh + 1e-10))) / (np.sum(np.log10(Ah + 1e-10)) + 1e-10)
    features['F28_HSS'] = (1 / (LHSCl + 1e-10)) * np.sqrt(np.sum((fh - LHSCl)**2 * Ah**2) / (np.sum(Ah**2) + 1e-10))
    features['F29_HSV'] = 1 - (np.sum(Ah[:-1] * Ah[1:]) / (np.sqrt(np.sum(Ah[:-1]**2)) * np.sqrt(np.sum(Ah[1:]**2)) + 1e-10)) if NH > 1 else 0
    
    # SF (Spectral Flux)
    features['F30_SF'] = np.sum((np.log(Y_vals[1:] + 1e-10) - np.log(Y_vals[:-1] + 1e-10))**2) / max(K-1, 1)
    
    xk_prime = np.diff(Y_vals)
    features['F31_FC'] = np.sum(xk_prime * Y_vals[1:]) / (2*np.pi * np.sum(Y_vals**2) + 1e-10)
    features['F32_MSF'] = np.sum(xk_prime**2) / (4*np.pi**2 * np.sum(Y_vals**2) + 1e-10)
    features['F33_RMSF2'] = np.sqrt(features['F32_MSF'])
    features['F34_GM'] = np.sum(f_vals * Y_vals) / Y_sum
    
    F34_mean = features['F34_GM']
    features['F35_STDA'] = np.sqrt(np.sum((f_vals - F34_mean)**2 * Y_vals) / max(K, 1))
    
    F36 = np.sqrt(np.sum(f_vals**2 * Y_vals) / Y_sum)
    F37 = np.sqrt(np.sum(f_vals**4 * Y_vals) / (np.sum(f_vals**2 * Y_vals) + 1e-10))
    F38 = np.sum(f_vals**2 * Y_vals) / np.sqrt(Y_sum * np.sum(f_vals**4 * Y_vals) + 1e-10)
    
    features['F36_ffcc'] = F36
    features['F37_ffdd'] = F37
    features['F38_ffee'] = F38
    features['F39_ffgg'] = F36 / (features['F35_STDA'] + 1e-10)
    
    features['F40_ASE'] = np.sum(P_vals)
    features['F41_ASF'] = np.exp(np.mean(np.log(P_vals + 1e-10))) / (np.mean(P_vals) + 1e-10)
    features['F42_ASS'] = np.sqrt(np.sum((np.log2((f_psd+1e-10)/1000) - np.mean(np.log2((f_psd+1e-10)/1000)))**2 * P_vals) / P_sum)
    features['F43_SC'] = np.sum(f_psd * P_vals) / P_sum
    features['F44_SNR'] = F1 / (F36 + 1e-10)
    # F45: Frequência abaixo da qual se concentra 85% da energia espectral
    cum_Y = np.cumsum(np.abs(Y_vals))
    srf_idx = np.searchsorted(cum_Y, 0.85 * cum_Y[-1]) if cum_Y[-1] > 0 else 0
    features['F45_SRF'] = float(f_vals[min(srf_idx, len(f_vals)-1)])
    
    # F46: Upper Limit of Harmonicity — frequência do maior harmônico
    max_h_idx = np.argmax(Ah) if len(Ah) > 0 else 0
    fulh = float(fh[max_h_idx]) if len(Ah) > 0 else 0.0
    features['F46_ULH'] = fulh

    return features

# ============================================================================
# FUNÇÃO 1: EXTRAÇÃO CONSOLIDADA (features_sem_relief.py original)
# ============================================================================

def extrair_features_todos_segmentos():
    """Extrai todas as features de todos os segmentos CSV nas subpastas"""
    print("=== EXTRAÇÃO DE FEATURES COMPLETAS ===")
    print("Processando todos os segmentos CSV...")
    
    todas_features = []
    nomes_segmentos = []
    condicoes = []
    labels = []
    
    arquivos_processados = 0
    arquivos_erro = 0
    
    # Percorre todas as subpastas
    for root, dirs, files in os.walk(pasta_dados):
        for file in files:
            if file.lower().endswith('.csv'):
                caminho_arquivo = os.path.join(root, file)
                try:
                    # Lê os dados do arquivo
                    dados = ler_dados_arquivo(caminho_arquivo)
                    
                    if len(dados) == 0:
                        print(f"Arquivo {file} não contém dados válidos, pulando...")
                        continue
                    
                    if len(dados) < 3:
                        print(f"Arquivo {file} tem apenas {len(dados)} pontos, pulando...")
                        continue
                    
                    print(f"Processando {file} com {len(dados)} pontos de dados...")
                    
                    dados = np.array(dados)
                    
                    # Calcula todas as features
                    features = calcular_features_completas(dados)
                    
                    todas_features.append(list(features.values()))
                    nomes_segmentos.append(file.replace('.csv', ''))
                    
                    # Obtém a condição (nome da pasta)
                    condicao = os.path.basename(root)
                    condicoes.append(condicao)
                    
                    # Define label baseado no nome da pasta
                    nome_pasta = condicao.lower()
                    if 'h' in nome_pasta or 'normal' in nome_pasta:
                        labels.append(0)  # Estado normal
                    elif 'fault' in nome_pasta or 'crack' in nome_pasta or 'erosion' in nome_pasta or 'unbalance' in nome_pasta:
                        labels.append(1)  # Estado com falha
                    else:
                        labels.append(0)  # Padrão como normal
                    
                    arquivos_processados += 1
                    if arquivos_processados % 100 == 0:
                        print(f"Processados {arquivos_processados} arquivos...")
                        
                except Exception as e:
                    print(f"Erro ao processar {caminho_arquivo}: {e}")
                    arquivos_erro += 1
                    continue
    
    print(f"Extraídas features de {len(todas_features)} segmentos")
    print(f"Arquivos processados com sucesso: {arquivos_processados}")
    print(f"Arquivos com erro: {arquivos_erro}")
    
    return todas_features, nomes_segmentos, condicoes, labels

def salvar_features_completas():
    """Salva todas as features extraídas"""
    print("\n=== SALVANDO FEATURES COMPLETAS ===")
    
    todas_features, nomes_segmentos, condicoes, labels = extrair_features_todos_segmentos()
    
    if not todas_features:
        print("Nenhum segmento válido encontrado para extração de features.")
        return
    
    # Obtém os nomes das features
    features_exemplo = calcular_features_completas(np.array([1, 2, 3, 4, 5]))
    colunas_features = list(features_exemplo.keys())
    
    # Cria DataFrame com todas as features e arredonda para limpeza visual
    df_features = pd.DataFrame(todas_features, columns=colunas_features)
    df_features = df_features.round(6)  # Reduz poluição decimal no arquivo
    df_features['segmento'] = nomes_segmentos
    df_features['condicao'] = condicoes
    df_features['label'] = labels
    
    print(f"Dataset criado com {len(df_features)} amostras e {len(colunas_features)} features")
    
    # Salva todas as features
    caminho_features = os.path.join(pasta_features, 'features_completas.csv')
    df_features.to_csv(caminho_features, index=False)
    
    # Salva estatísticas das features
    estatisticas_features = df_features[colunas_features].describe()
    caminho_estatisticas = os.path.join(pasta_features, 'estatisticas_features_completas.csv')
    estatisticas_features.to_csv(caminho_estatisticas)
    
    # Salva informações dos segmentos
    info_segmentos = df_features[['segmento', 'condicao', 'label']].copy()
    caminho_info = os.path.join(pasta_features, 'info_segmentos_completos.csv')
    info_segmentos.to_csv(caminho_info, index=False)
    
    # Salva features por condição
    pasta_por_condicao = os.path.join(pasta_features, 'features_por_condicao')
    os.makedirs(pasta_por_condicao, exist_ok=True)
    
    for condicao in df_features['condicao'].unique():
        df_condicao = df_features[df_features['condicao'] == condicao]
        caminho_condicao = os.path.join(pasta_por_condicao, f'features_{condicao.replace(" ", "_").replace("-", "_")}.csv')
        df_condicao.to_csv(caminho_condicao, index=False)
    
    print(f"\nResultados salvos:")
    print(f"- Features completas: {caminho_features}")
    print(f"- Estatísticas das features: {caminho_estatisticas}")
    print(f"- Informações dos segmentos: {caminho_info}")
    print(f"- Features por condição: {pasta_por_condicao}")
    
    # Estatísticas dos dados
    print(f"\nEstatísticas dos dados:")
    print(f"- Total de amostras: {len(df_features)}")
    labels_array = np.array(labels)
    print(f"- Amostras normais (label 0): {sum(labels_array == 0)}")
    print(f"- Amostras com falha (label 1): {sum(labels_array == 1)}")
    print(f"- Features extraídas: {len(colunas_features)}")
    print(f"- Condições únicas: {len(df_features['condicao'].unique())}")
    
    # Mostra as condições encontradas
    print(f"\nCondições encontradas:")
    for i, condicao in enumerate(df_features['condicao'].unique(), 1):
        count = len(df_features[df_features['condicao'] == condicao])
        print(f"{i}. {condicao} ({count} segmentos)")
    
    # Mostra as primeiras features como exemplo
    print(f"\nPrimeiras 20 features extraídas:")
    for i, feature in enumerate(colunas_features[:20], 1):
        print(f"{i}. {feature}")
    
    print(f"... e mais {len(colunas_features) - 20} features")

# ============================================================================
# FUNÇÃO 2: EXTRAÇÃO POR SEGMENTO INDIVIDUAL (extrair_features_por_segmento.py)
# ============================================================================

def extrair_features_por_segmento(pasta_condicao):
    """Extrai features de cada segmento individualmente"""
    nome_condicao = os.path.basename(pasta_condicao)
    print(f"\n--- Processando: {nome_condicao} ---")
    
    # Cria pasta para a condição
    pasta_condicao_features = os.path.join(pasta_segmentos, nome_condicao)
    os.makedirs(pasta_condicao_features, exist_ok=True)
    
    arquivos_processados = 0
    arquivos_erro = 0
    
    # Lista todos os arquivos CSV na pasta
    arquivos_csv = [f for f in os.listdir(pasta_condicao) if f.lower().endswith('.csv')]
    arquivos_csv.sort()  # Ordena os arquivos
    
    print(f"Encontrados {len(arquivos_csv)} arquivos CSV")
    
    for arquivo in arquivos_csv:
        caminho_arquivo = os.path.join(pasta_condicao, arquivo)
        nome_segmento = arquivo.replace('.csv', '')
        
        try:
            # Lê os dados do arquivo
            dados = ler_dados_arquivo(caminho_arquivo)
            
            if len(dados) == 0:
                print(f"  Arquivo {arquivo} não contém dados válidos, pulando...")
                continue
            
            if len(dados) < 3:
                print(f"  Arquivo {arquivo} tem apenas {len(dados)} pontos, pulando...")
                continue
            
            dados = np.array(dados)
            
            # Calcula todas as features
            features = calcular_features_completas(dados)
            
            # Cria DataFrame APENAS com as 169 features numéricas
            df_features = pd.DataFrame([features])
            # Garante que todos os valores são numéricos
            for col in df_features.columns:
                df_features[col] = pd.to_numeric(df_features[col], errors='coerce').fillna(0.0)
            df_features = df_features.round(6)
            
            # Salva features do segmento individual (APENAS NUMEROS)
            caminho_segmento = os.path.join(pasta_condicao_features, f'features_{nome_segmento}.csv')
            df_features.to_csv(caminho_segmento, index=False)
            
            arquivos_processados += 1
            
            # Mostra progresso a cada 20 arquivos
            if arquivos_processados % 20 == 0:
                print(f"  Processados {arquivos_processados}/{len(arquivos_csv)} arquivos...")
            
        except Exception as e:
            print(f"  Erro ao processar {arquivo}: {e}")
            arquivos_erro += 1
            continue
    
    print(f"  > Concluído: {arquivos_processados} arquivos processados, {arquivos_erro} erros")
    return arquivos_processados, arquivos_erro

# ============================================================================
# FUNÇÃO 3: PROCESSAMENTO DE TODAS AS SUBPASTAS (extrair_features_todas_subpastas.py)
# ============================================================================

def processar_todas_subpastas():
    """Processa todas as subpastas de dados_convertidos_csv"""
    print("=== EXTRAÇÃO DE FEATURES POR SEGMENTO - TODAS AS SUBPASTAS ===")
    print(f"Pasta de dados: {pasta_dados}")
    print(f"Pasta de resultados: {pasta_features}")
    
    if not os.path.exists(pasta_dados):
        print(f"ERRO: Pasta de dados não encontrada: {pasta_dados}")
        return
    
    # Lista todas as subpastas
    subpastas = [d for d in os.listdir(pasta_dados) if os.path.isdir(os.path.join(pasta_dados, d))]
    subpastas.sort()
    
    print(f"\nEncontradas {len(subpastas)} subpastas:")
    for i, subpasta in enumerate(subpastas, 1):
        print(f"  {i}. {subpasta}")
    
    total_arquivos_processados = 0
    total_arquivos_erro = 0
    
    # Processa cada subpasta
    for i, subpasta in enumerate(subpastas, 1):
        pasta_condicao = os.path.join(pasta_dados, subpasta)
        print(f"\n[{i}/{len(subpastas)}] Processando subpasta: {subpasta}")
        
        arquivos_processados, arquivos_erro = extrair_features_por_segmento(pasta_condicao)
        total_arquivos_processados += arquivos_processados
        total_arquivos_erro += arquivos_erro
    
    print(f"\n=== PROCESSO CONCLUÍDO ===")
    print(f"Total de subpastas processadas: {len(subpastas)}")
    print(f"Total de segmentos processados: {total_arquivos_processados}")
    print(f"Total de segmentos com erro: {total_arquivos_erro}")
    print(f"Features salvas em: {pasta_segmentos}")
    
    # Mostra estrutura das pastas criadas
    print(f"\nEstrutura das pastas criadas:")
    for subpasta in subpastas:
        pasta_condicao_features = os.path.join(pasta_segmentos, subpasta)
        if os.path.exists(pasta_condicao_features):
            num_arquivos = len([f for f in os.listdir(pasta_condicao_features) if f.endswith('.csv')])
            print(f"  {subpasta}/ - {num_arquivos} arquivos de features")

# ============================================================================
# MENU PRINCIPAL
# ============================================================================

def main():
    """Função principal - executa automaticamente a extração por segmento individual"""
    print("=== SISTEMA DE EXTRAÇÃO DE FEATURES SEM RELIEF ===")
    print(f"Pasta de dados: {pasta_dados}")
    print(f"Pasta de resultados: {pasta_features}")
    
    # Verifica se as pastas existem
    if not os.path.exists(pasta_dados):
        print(f"ERRO: Pasta de dados não encontrada: {pasta_dados}")
        return
    
    print("\n" + "="*60)
    print("EXECUTANDO EXTRAÇÃO DE FEATURES POR SEGMENTO INDIVIDUAL")
    print("PARA TODAS AS SUBPASTAS AUTOMATICAMENTE")
    print("="*60)
    
    # Executa automaticamente a extração por segmento individual para todas as subpastas
    processar_todas_subpastas()
    
    print("\n=== PROCESSO CONCLUÍDO AUTOMATICAMENTE ===")

if __name__ == "__main__":
    main()
