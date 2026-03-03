from bs4 import BeautifulSoup
import re


def extrair_sessoes(html):
    """
    Extrai todas as sessões de cinema do HTML fornecido.
    Retorna uma lista de dicionários com informações sobre cada cinema e suas sessões.
    
    Args:
        html: String HTML ou objeto BeautifulSoup
        
    Returns:
        Lista de dicionários com estrutura:
        {
            'cinema': str,
            'endereco': str,
            'sessoes': [
                {
                    'tipo': str,
                    'horarios': list[str]
                }
            ]
        }
    """
    if isinstance(html, str):
        soup = BeautifulSoup(html, 'html.parser')
    else:
        soup = html
    
    sessoes_por_cinema = []
    
    # Encontra todos os containers de cinema (divs com classe bg-ing-neutral-600)
    containers_cinema = soup.find_all('div', class_='bg-ing-neutral-600')
    
    for container in containers_cinema:
        # Extrai o nome do cinema
        nome_cinema_elem = container.find('h2', class_='text-ing-neutral')
        if not nome_cinema_elem:
            continue
            
        nome_cinema = nome_cinema_elem.get_text(strip=True)
        
        # Extrai o endereço se disponível
        endereco_elem = container.find('span', class_='hidden')
        endereco = endereco_elem.get_text(strip=True) if endereco_elem else ""
        
        # Encontra todas as seções de sessões (cada uma pode ter um tipo diferente)
        # Procura por divs que contêm grupos de sessões
        grupos_sessao = container.find_all('div', class_='mb-6')
        
        sessoes_cinema = []
        
        for grupo in grupos_sessao:
            # Extrai o tipo de sessão (Dublado, Normal, Legendado, etc.)
            tipo_badge = grupo.find('div', class_='bg-ing-blue')
            tipo_sessao = tipo_badge.get_text(strip=True) if tipo_badge else "Normal"
            
            # Encontra todos os horários neste grupo
            horarios = []
            links_sessao = grupo.find_all('a', href=lambda x: x and 'checkout.ingresso.com' in x)
            
            for link in links_sessao:
                # Procura pelo span com o horário
                span_horario = link.find('span', {'data-testid': 'animated-label'})
                if span_horario:
                    horario = span_horario.get_text(strip=True)
                    # Valida se é um horário válido (formato HH:MM)
                    if re.match(r'^\d{2}:\d{2}$', horario):
                        horarios.append(horario)
            
            if horarios:
                sessoes_cinema.append({
                    'tipo': tipo_sessao,
                    'horarios': sorted(horarios)  # Ordena os horários
                })
        
        # Se não encontrou grupos específicos, tenta método alternativo
        if not sessoes_cinema:
            # Procura diretamente por links de sessão no container
            links_sessao = container.find_all('a', href=lambda x: x and 'checkout.ingresso.com' in x)
            horarios = []
            
            for link in links_sessao:
                span_horario = link.find('span', {'data-testid': 'animated-label'})
                if span_horario:
                    horario = span_horario.get_text(strip=True)
                    if re.match(r'^\d{2}:\d{2}$', horario):
                        horarios.append(horario)
            
            # Tenta encontrar o tipo de sessão
            tipo_badge = container.find('div', class_='bg-ing-blue')
            tipo_sessao = tipo_badge.get_text(strip=True) if tipo_badge else "Normal"
            
            if horarios:
                sessoes_cinema.append({
                    'tipo': tipo_sessao,
                    'horarios': sorted(horarios)
                })
        
        if sessoes_cinema:
            sessoes_por_cinema.append({
                'cinema': nome_cinema,
                'endereco': endereco,
                'sessoes': sessoes_cinema
            })
    
    return sessoes_por_cinema


def imprimir_sessoes(sessoes):
    """
    Imprime as sessões de forma formatada.
    
    Args:
        sessoes: Lista retornada por extrair_sessoes()
    """
    print("=" * 70)
    print("SESSÕES DE CINEMA EXTRAÍDAS")
    print("=" * 70)
    print()
    
    if not sessoes:
        print("Nenhuma sessão encontrada.")
        return
    
    for idx, cinema_data in enumerate(sessoes, 1):
        print(f"CINEMA {idx}: {cinema_data['cinema']}")
        if cinema_data['endereco']:
            print(f"Endereço: {cinema_data['endereco']}")
        print()
        
        for sessao in cinema_data['sessoes']:
            print(f"  Tipo: {sessao['tipo']}")
            print(f"  Horários: {', '.join(sessao['horarios'])}")
            print()
        
        print("-" * 70)
        print()


if __name__ == "__main__":
    # HTML de exemplo fornecido pelo usuário
    html_content = """<div><div class="border-ing-neutral-500 z-3 mb-3 flex border-b-2 py-0 lg:mb-0"><a data-selected="true" class="grow lg:grow-0 border-b-2 border-solid cursor-pointer px-6 pt-4 pb-2 lg:pb-3 text-center font-uol text-base lg:text-lg font-normal whitespace-nowrap focus-visible:outline-hidden relative top-[2px] border-b-4 border-ing-blue font-uol-bold text-lg lg:text-xl pointer-events-none text-ing-neutral sm:text-base" id="sessoes" href="https://www.ingresso.com/filme/zootopia-2/sessoes?city=paulista">Sessões</a><a data-selected="false" class="grow lg:grow-0 border-b-2 border-solid cursor-pointer px-6 pt-4 pb-2 lg:pb-3 text-center font-uol text-base lg:text-lg font-normal whitespace-nowrap focus-visible:outline-hidden relative top-[2px] border-ing-neutral-500 text-ing-neutral-200 sm:text-base" id="sobre" href="https://www.ingresso.com/filme/zootopia-2/sobre?city=paulista">Sobre o filme</a></div><div class="mx-3 my-5 lg:mx-0 lg:mb-8"><div class="bg-ing-neutral-600 mt-6 flex flex-col rounded-2xl px-[9px] py-4 lg:px-5" id="cinesystem-paulista"><div class="flex translate-y-[-15%]"><div class="border-b-ing-neutral-500 mt-5 flex w-full flex-col justify-between border-b border-solid pb-2 lg:mb-2 lg:flex-row"><div class="mb-4 flex items-center"><div class="ml-3 flex flex-col lg:ml-4"><a class="text-left no-underline" href="https://www.ingresso.com/cinema/cinesystem-paulista?city=paulista"><h2 class="text-ing-neutral line-clamp-3 flex items-center lg:mb-1">Cinesystem Paulista</h2></a><span class="hidden text-sm text-[#999] lg:block">RODOVIA PE-15 , 0 | Centro</span></div></div></div></div><div class="flex flex-col"><div class="mb-6 flex flex-col last:mb-3 lg:mb-8"><div class="relative flex gap-[10px]"><div class=""><div class="py-1 px-2 uppercase font-uol-bold text-[10px] rounded-[5px] tracking-wider lg:py-1 lg:px-4 lg:leading-snug bg-ing-blue text-ing-neutral inline-table h-6">Dublado</div></div></div><div class="mt-2 flex flex-wrap gap-2 lg:mt-4"><a href="https://checkout.ingresso.com/?sessionId=84137162&amp;partnership=home" class="justify-center font-uol inline-flex items-center gap-2 whitespace-nowrap focus-visible:outline-hidden focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none hover:opacity-70 border-ing-blue-400 text-ing-blue-400 border-2 bg-transparent disabled:border-ing-neutral-200 disabled:text-ing-neutral-200 h-10 text-base rounded-[10px] group px-7 lg:h-12 lg:px-3 lg:text-xl" target="_self" rel="noreferrer noopener"><div class="lg:before:font-uol relative box-border flex w-auto items-center justify-center text-center before:backface-hidden lg:w-auto lg:overflow-hidden lg:before:inline-block lg:before:translate-y-[-200%] lg:before:duration-[0.25s] lg:before:content-['Comprar'] lg:group-hover:before:translate-y-0"><span data-testid="animated-label" class="lg:absolute lg:right-0 lg:left-0 lg:inline-block lg:duration-[0.25s] lg:group-hover:translate-y-[200%]">14:00</span></div></a><a href="https://checkout.ingresso.com/?sessionId=84137396&amp;partnership=home" class="justify-center font-uol inline-flex items-center gap-2 whitespace-nowrap focus-visible:outline-hidden focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none hover:opacity-70 border-ing-blue-400 text-ing-blue-400 border-2 bg-transparent disabled:border-ing-neutral-200 disabled:text-ing-neutral-200 h-10 text-base rounded-[10px] group px-7 lg:h-12 lg:px-3 lg:text-xl" target="_self" rel="noreferrer noopener"><div class="lg:before:font-uol relative box-border flex w-auto items-center justify-center text-center before:backface-hidden lg:w-auto lg:overflow-hidden lg:before:inline-block lg:before:translate-y-[-200%] lg:before:duration-[0.25s] lg:before:content-['Comprar'] lg:group-hover:before:translate-y-0"><span data-testid="animated-label" class="lg:absolute lg:right-0 lg:left-0 lg:inline-block lg:duration-[0.25s] lg:group-hover:translate-y-[200%]">15:00</span></div></a><a href="https://checkout.ingresso.com/?sessionId=84137449&amp;partnership=home" class="justify-center font-uol inline-flex items-center gap-2 whitespace-nowrap focus-visible:outline-hidden focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none hover:opacity-70 border-ing-blue-400 text-ing-blue-400 border-2 bg-transparent disabled:border-ing-neutral-200 disabled:text-ing-neutral-200 h-10 text-base rounded-[10px] group px-7 lg:h-12 lg:px-3 lg:text-xl" target="_self" rel="noreferrer noopener"><div class="lg:before:font-uol relative box-border flex w-auto items-center justify-center text-center before:backface-hidden lg:w-auto lg:overflow-hidden lg:before:inline-block lg:before:translate-y-[-200%] lg:before:duration-[0.25s] lg:before:content-['Comprar'] lg:group-hover:before:translate-y-0"><span data-testid="animated-label" class="lg:absolute lg:right-0 lg:left-0 lg:inline-block lg:duration-[0.25s] lg:group-hover:translate-y-[200%]">17:15</span></div></a></div></div></div></div></div>"""
    
    # Executa a extração
    sessoes = extrair_sessoes(html_content)
    
    # Imprime os resultados
    imprimir_sessoes(sessoes)
