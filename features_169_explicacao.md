# Explicação das 169 Features (Artigo Sensors 2024, 24, 5400)

Este documento detalha o nome e o cálculo de cada uma das 169 features hand-crafted implementadas no código para extração a partir de sinais de monitoramento de condição (como vibração). O conjunto é dividido em **123 features no domínio do tempo** e **46 features no domínio da frequência**.

---

## 🕒 Domínio do Tempo (T1 a T123)

### Estatísticas Básicas (T1 a T9)
* **T1_Mean**: Média do sinal. Mede o valor central ou o deslocamento DC do sinal.
* **T2_Variance**: Variância. Mede a dispersão dos pontos de dados em relação à média.
* **T3_STD**: Desvio Padrão. Mede o espalhamento dos dados (raiz quadrada da variância).
* **T4_RMS**: Root Mean Square (Valor Quadrático Médio). Mede a energia média do sinal, muito sensível à amplitude global da vibração.
* **T5_Max**: Valor Máximo do sinal.
* **T6_Kurtosis**: Curtose. Mede o "peso" das caudas da distribuição. Altos valores indicam presença de picos/impactos anormais (comum em falhas de rolamentos).
* **T7_Skewness**: Assimetria. Mede a assimetria da distribuição do sinal em torno da média.
* **T8_EO**: Energy Operator (Operador de Energia de Teager). Realça mudanças transitórias na amplitude e frequência simultaneamente.
* **T9_Mean_Abs**: Média dos Valores Absolutos. Semelhante à média, mas considerando apenas a magnitude do sinal.

### Fatores de Forma e Perfil (T10 a T14)
* **T10_SRAV**: Square Root Amplitude Value. Quadrado da média da raiz quadrada dos valores absolutos.
* **T11_SF**: Shape Factor (Fator de Forma). Calculado como RMS / Mean_Abs. Avalia a forma geral do sinal.
* **T12_IF**: Impulse Factor (Fator de Impulso). Max / Mean_Abs. Avalia a severidade de impactos no sinal.
* **T13_CF**: Crest Factor (Fator de Crista). Max / RMS. Indica quão extremos são os picos em relação à energia média (bom para estágios iniciais de falha).
* **T14_CLF**: Clearance Factor (Fator de Folga). Max / SRAV. Sensível a problemas de folga mecânica.

### Features Híbridas e Erro (T15 a T20)
* **T15_CPT1**: CPT1. Feature logarítmica baseada na variância.
* **T16_CPT2**: CPT2. Feature exponencial baseada na média.
* **T17_CPT3**: CPT3. Média da raiz quadrada dos valores.
* **T18_MSE**: Erro Quadrático Médio em relação à média.
* **T19_LLR**: Razão Log-log (Log-log Ratio) baseada na amplitude e desvio padrão.
* **T20_SDIF**: Fator de Impulso do Desvio Padrão (STD / Mean_Abs).

### Momentos Estatísticos (T21 a T24)
* **T21_FIFTHM**: 5º Momento Estatístico central.
* **T22_SIXTHM**: 6º Momento Estatístico central.
* **T23_NM5**: 5º Momento Normalizado. Momento 5 dividido por (STD)^5.
* **T24_KTHCM**: 3º Momento central (K=3).

### Fatores de Razão e Indicadores de Pulso (T25 a T36)
* **T25_PI**: Pulse Index (Índice de Pulso). Max / Mean.
* **T26_MI**: Margin Index (Índice de Margem). Max / SRAV.
* **T27_MDR**: Mean Deviation Ratio. Mean / STD.
* **T28_DVARV**: Difference Absolute Variance Value. Variância baseada nas diferenças do sinal.
* **T29_Min**: Valor mínimo do sinal.
* **T30_Peak**: Valor de Pico (amplitude de pico a pico dividida por 2).
* **T31_P2P**: Valor Pico a Pico (Max - Min).
* **T32_Hist_LB**: Limite inferior estimado do histograma.
* **T33_Hist_UB**: Limite superior estimado do histograma.
* **T34_LF**: Latitude Factor (Fator de Latitude). Max_Abs / SRAV.
* **T35_NNNL**: Normalized Negative Log-Likelihood baseada no desvio padrão e RMS.
* **T36_WI**: Waveform Indicator. RMS / Mean.

### Entropias (T37 a T41)
* **T37_Shannon_Entropy**: Entropia de Shannon calculada no histograma de probabilidade. Mede a incerteza do sinal.
* **T38_LEE**: Log Energy Entropy.
* **T39_Threshold_Entropy**: Entropia contada por um limiar de energia.
* **T40_Sure_Entropy**: Entropia tipo SURE baseada num limiar p=0.2.
* **T41_Norm_Entropy**: Entropia da norma.

### Características de Contagem (T42 a T46)
* **T42_SSC**: Slope Sign Change. Número de vezes que a inclinação (derivada) muda de sinal.
* **T43_ZC**: Zero Crossing. Número de vezes que o sinal cruza o zero.
* **T44_Wilson_Amplitude**: Contagem de mudanças de amplitude maiores que um limiar.
* **T45_MYOP**: Taxa percentual de Miopulso.
* **T46_Wavelength**: Wavelength (Soma das diferenças absolutas do sinal).

### Indicadores e Integrações de Sinal (T47 a T66)
* **T47_Log_Detector**: Detector logarítmico de amplitude.
* **T48_MA**: Média de Amplitude das derivadas.
* **T49_Energy**: Energia Total do sinal (soma dos valores ao quadrado).
* **T50_Integrated_Signal**: Sinal integrado (soma dos valores absolutos).
* **T51_MMAV1**: Valor absoluto médio modificado 1 (ponderado).
* **T52_MMAV2**: Valor absoluto médio modificado 2 (ponderado com curva trapezoidal).
* **T53_MAVSLP**: MAVSLP (Inclinação do MMAV).
* **T54_DRMS**: Delta RMS.
* **T55_RSSQ**: Raiz da Soma dos Quadrados.
* **T56_WSSRA**: Média da raiz quadrada dos valores.
* **T57_LogRMS**: Logaritmo do RMS.
* **T58_CVS**: Velocidade de Condução do Sinal.
* **T59_AAC**: Mudança de amplitude média (Average Amplitude Change).
* **T60_WNLL**: Weibull Negative Log-Likelihood baseada num modelo matemático.
* **T61_V_ORDER3**: Raiz cúbica da média das amplitudes ao cubo.
* **T62_MFL**: Maximum Fractal Length.
* **T63_DASDV**: Difference Absolute STD (Desvio Padrão das diferenças).
* **T64_TM**: Momentos temporais de ordem superior (Ordem 3).
* **T65_ACF**: Valor de autocorrelação com lag 1.
* **T66_ADF**: Amplitude Density Function.

### Perfil e Rugosidade do Sinal (T67 a T86)
*Estas features analisam o sinal como se fosse o perfil de uma superfície.*
* **T67_NROT**: Contagem de picos acima do limiar de 70% do máximo.
* **T68_SOP**: Mean Slope of Profile (Derivada média do perfil).
* **T69_meanWavelength**: Comprimento de onda médio.
* **T70_MSBP**: Mean Spacing of Adjacent Peaks (Espaçamento entre picos).
* **T71_NRZDIN**: NRZDIN (Médias baseadas em picos e vales).
* **T72_Rpm**: Altura média dos picos em relação a zero.
* **T73_Rvm**: Profundidade média dos vales.
* **T74_RHZ**: Third point rugosity mean (Diferença entre o 3º maior pico e 3º vale).
* **T75_NPP**: Number of Peaks in Profile.
* **T76_Sm**: Mean spacing at mean line.
* **T77_PC**: Peak Count.
* **T78_PSF**: Profile Solidity Factor (Min / MaxAbs).
* **T79_RLP**: Comprimento Relativo do Perfil.
* **T80_Rp**: Raio médio de curvatura de pico.
* **T81_SFP**: Stepness Factor of Profile.
* **T82_SlopeRMS**: RMS da inclinação do perfil.
* **T83_SMR**: Espaçamento médio angular.
* **T84_Mean_Inflection**: Porcentagem de pontos de inflexão no sinal.
* **T85_NRZISO**: NRZISO (Altura das irregularidades).
* **T86_WF**: Waviness Factor.

### Estatísticas e Contagens TS-Fresh Inspired (T87 a T107)
* **T87_AGGA**: Estimativa de Autocorrelação Aggregada.
* **T88_C3**: Feature C3 (Medida de não-linearidade do sinal temporal).
* **T89_CAM**: Count Above Mean.
* **T90_CBM**: Count Below Mean.
* **T91_FLOM**: Primeira Localização do Máximo (porcentagem no tempo).
* **T92_FLOMIN**: Primeira Localização do Mínimo.
* **T93_HD**: Has Duplicate (Booleano 1 ou 0).
* **T94_HDMAX**: Has Duplicate Max.
* **T95_HDMIN**: Has Duplicate Min.
* **T96_LSD**: Large Standard Deviation (Verifica se STD é grande comparado ao P2P).
* **T97_LLOM**: Última Localização do Máximo.
* **T98_LLOMIN**: Última Localização do Mínimo.
* **T99_LSAM**: Longest Strike Above Mean (Maior sequência de pontos acima da média).
* **T100_LSBM**: Longest Strike Below Mean.
* **T101_MSDC**: Mean Second Derivate Central (Segunda derivada central).
* **T102_PRDAD**: Percentage of Recurring Data Points.
* **T103_PRVAV**: Percentage of Recurring Values.
* **T104_RC**: Range Count (Quantidade de valores dentro de 1 STD da média).
* **T105_RBRS**: Ratio Beyond r Sigma (Pontos que estouram 1 STD).
* **T106_SORDP**: Sum of Recurring Data Points.
* **T107_SORV**: Sum of Recurring Values.

### Fatores Composição e Frações (T108 a T112)
* **T108_ffbb**: Fator B baseado na Curtose, Crest Factor e STD.
* **T109_Talaf**: Indicador Talaf. Combinação logarítmica de Curtose e RMS.
* **T110_Thikat**: Indicador Thikat.
* **T111_Siana**: Indicador Siana.
* **T112_Inthar**: Indicador Inthar.

### Features de Áudio e Quadro (T113 a T123)
* **T113_AP**: Audio Power (Potência em quadros de 256 pontos).
* **T114_Env**: Envelope temporal (Raiz do AP).
* **T115_ZCRn**: Zero Crossing Rate normalizado por quadros.
* **T116_SSI**: Integral Quadrática Simples (Energia).
* **T117_LAT**: Runtime log (Distância em tempo entre o pico máximo e o pico mínimo).
* **T118_TC**: Centroide Temporal.
* **T119_HR**: Harmonic Ratio (Razão baseada na autocorrelação do sinal temporal).
* **T120_HZCRR**: High Zero-Crossing Rate Ratio.
* **T121_LSTER**: Low Energy Ratio Short-Term.
* **T122_INDI**: Indicador de Saúde de Máquina (RMS / STD).
* **T123_ffaa**: Fator A baseado no valor Máximo, STD e Sexto Momento.

---

## 📈 Domínio da Frequência (F1 a F46)

### Estatísticas do Espectro (F1 a F7)
*Calculadas sobre as amplitudes do espectro da FFT.*
* **F1_Mean_Freq**: Frequência média ponderada pelo espectro.
* **F2_Var_Freq**: Variância da frequência.
* **F3_Skew_Freq**: Assimetria do espectro de frequência.
* **F4_Kurt_Freq**: Curtose do espectro de frequência.
* **F5_Central_Freq**: Frequência Central ponderada.
* **F6_STDF**: Desvio padrão da distribuição de frequências.
* **F7_RMSF**: Valor RMS calculado no domínio da frequência.

### Parâmetros Compostos e Entropia Espectral (F8 a F15)
* **F8_CP1** a **F12_CP5**: Parâmetros compostos criados combinando momentos estatísticos (F5, F6) e amplitudes espectrais.
* **F13_Spectral_Centroid**: Centroide Espectral (O "centro de massa" do espectro).
* **F14_Spectral_Spread**: Espalhamento do espectro em torno do centroide.
* **F15_Spectral_Entropy**: Entropia Espectral. Mede a complexidade ou pico do espectro (ruído branco tem alta entropia, tons puros têm baixa).

### Momentos Espectrais no Espectro de Potência (F16 a F25)
*Calculados usando PSD (Densidade Espectral de Potência).*
* **F16_Total_Power**: Potência total do sinal.
* **F17_Median_Freq**: Frequência onde ocorre a metade da potência.
* **F18_PKF**: Peak Frequency. A frequência que contém a maior energia de vibração.
* **F19_Spect_M1**: Primeiro Momento Espectral.
* **F20_Spect_M2**: Segundo Momento Espectral.
* **F21_Spect_M3**: Terceiro Momento Espectral.
* **F22_Spect_M4**: Quarto Momento Espectral.
* **F23_VCF**: Variance of Central Frequency (Variância baseada nos momentos).
* **F24_Freq_Deform**: Deformação de Frequência.
* **F25_FR**: Frequency Ratio. Razão entre a potência da banda de baixa frequência pela banda de alta frequência.

### Características Harmônicas (F26 a F29)
*Isolam picos harmônicos do espectro base (frequências múltiplas).*
* **F26_HSC**: Harmonic Spectral Centroid (Centroide apenas dos harmônicos).
* **F27_HSD**: Harmonic Spectral Deviation (Desvio em relação ao envelope harmônico).
* **F28_HSS**: Harmonic Spectral Spread (Espalhamento dos harmônicos).
* **F29_HSV**: Harmonic Spectral Variation (Variação entre harmônicos adjacentes).

### Fluxo Espectral e Fatores de Forma Frequenciais (F30 a F39)
* **F30_SF**: Spectral Flux. Taxa local de mudança espectral.
* **F31_FC**: Frequency Centre (Centro de Frequência).
* **F32_MSF**: Frequência Média Quadrática.
* **F33_RMSF2**: Raiz quadrada do MSF.
* **F34_GM**: Grand Mean. Média Global ponderada.
* **F35_STDA**: Desvio padrão em relação a GM.
* **F36_ffcc**, **F37_ffdd**, **F38_ffee**, **F39_ffgg**: Fatores C, D, E e G. Avaliam proporções do espectro para isolar faixas onde falhas mecânicas como pitting ou desgaste costumam gerar ressonância.

### Áudio Envelope e SNR (F40 a F46)
* **F40_ASE**: Audio Spectrum Envelope.
* **F41_ASF**: Audio Spectrum Flatness (Quão "plano" é o espectro, similar ao ruído branco).
* **F42_ASS**: Audio Spectrum Spread no espectro logarítmico.
* **F43_SC**: Power Spectral Centroid num segmento de potência.
* **F44_SNR**: Sinal-Ruído (Razão entre a frequência Média e o Fator C).
* **F45_SRF**: Spectral Rolloff Frequency. A frequência abaixo da qual se concentra 85% da potência espectral.
* **F46_ULH**: Upper Limit of Harmonicity. Mede o limite logarítmico de harmonicidade do espectro.
