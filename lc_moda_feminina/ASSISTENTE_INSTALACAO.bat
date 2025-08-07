@echo off
title LC Moda Feminina - Assistente de Instalacao
color 0B

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║               ASSISTENTE DE INSTALACAO               ║
echo  ║                  LC MODA FEMININA                    ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Este assistente ira guia-lo na instalacao do sistema.
echo.

:menu
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                    OPCOES DE INSTALACAO              ║
echo  ╠══════════════════════════════════════════════════════╣
echo  ║                                                      ║
echo  ║  1. Instalacao Rapida (Recomendada)                 ║
echo  ║     → Instala tudo automaticamente                   ║
echo  ║                                                      ║
echo  ║  2. Escolher Local de Instalacao                    ║
echo  ║     → Permite escolher onde instalar                ║
echo  ║                                                      ║
echo  ║  3. Instalacao Portátil (Pendrive/USB)              ║
echo  ║     → Para usar em qualquer computador              ║
echo  ║                                                      ║
echo  ║  4. Apenas Configurar (ja instalado)                ║
echo  ║     → Sistema ja copiado, apenas configurar         ║
echo  ║                                                      ║
echo  ║  0. Sair                                             ║
echo  ║                                                      ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

set /p opcao="Digite sua opcao (1-4 ou 0): "

if "%opcao%"=="1" goto instalacao_rapida
if "%opcao%"=="2" goto escolher_local
if "%opcao%"=="3" goto instalacao_portatil
if "%opcao%"=="4" goto apenas_configurar
if "%opcao%"=="0" goto sair
goto menu

:instalacao_rapida
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                 INSTALACAO RAPIDA                    ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  O sistema sera instalado em: C:\LC_Moda_Feminina\
echo.
echo  Criando diretorio...
if not exist "C:\LC_Moda_Feminina" mkdir "C:\LC_Moda_Feminina"

echo  Copiando arquivos do sistema...
xcopy "%~dp0*" "C:\LC_Moda_Feminina\" /E /I /H /Y >nul 2>&1

if exist "C:\LC_Moda_Feminina\INSTALAR_SISTEMA.bat" (
    echo  ✅ Arquivos copiados com sucesso!
    echo.
    echo  Executando configuracao automatica...
    cd /d "C:\LC_Moda_Feminina\"
    call INSTALAR_SISTEMA.bat
) else (
    echo  ❌ Erro ao copiar arquivos!
    pause
)
goto fim

:escolher_local
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║               ESCOLHER LOCAL DE INSTALACAO           ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Locais sugeridos:
echo  1. C:\LC_Moda_Feminina\          (Recomendado)
echo  2. C:\Programas\LC_Moda_Feminina\
echo  3. %USERPROFILE%\Desktop\LC_Moda_Feminina\
echo  4. D:\LC_Moda_Feminina\
echo.
set /p caminho="Digite o caminho completo ou escolha (1-4): "

if "%caminho%"=="1" set "caminho=C:\LC_Moda_Feminina\"
if "%caminho%"=="2" set "caminho=C:\Programas\LC_Moda_Feminina\"
if "%caminho%"=="3" set "caminho=%USERPROFILE%\Desktop\LC_Moda_Feminina\"
if "%caminho%"=="4" set "caminho=D:\LC_Moda_Feminina\"

echo.
echo  Instalando em: %caminho%
if not exist "%caminho%" mkdir "%caminho%"
xcopy "%~dp0*" "%caminho%" /E /I /H /Y >nul 2>&1

if exist "%caminho%\INSTALAR_SISTEMA.bat" (
    echo  ✅ Instalacao concluida!
    cd /d "%caminho%"
    call INSTALAR_SISTEMA.bat
) else (
    echo  ❌ Erro na instalacao!
    pause
)
goto fim

:instalacao_portatil
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                INSTALACAO PORTÁTIL                   ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Para instalacao portatil:
echo  1. Copie esta pasta completa para seu pendrive/USB
echo  2. Execute este assistente do pendrive
echo  3. O sistema funcionara de qualquer computador
echo.
echo  Configurando para uso portatil...
call INSTALAR_SISTEMA.bat
goto fim

:apenas_configurar
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                APENAS CONFIGURAR                     ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  Executando configuracao do sistema...
call INSTALAR_SISTEMA.bat
goto fim

:sair
echo.
echo  Instalacao cancelada pelo usuario.
pause
exit

:fim
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                  INSTALACAO CONCLUIDA!               ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
echo  ✅ Sistema instalado e configurado com sucesso!
echo.
echo  🚀 Para usar o sistema:
echo     → Clique duas vezes em "LC_MODA_FEMININA.bat"
echo     → OU use o atalho criado na area de trabalho
echo.
echo  👤 Credenciais de acesso:
echo     Usuario: layane
echo     Senha: 2024
echo.
pause
