import argparse
import requests
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def buscar_cotacao(moedas):
    """Busca cotação na API. Retorna None se falhar."""
    url = f"https://economia.awesomeapi.com.br/last/{moedas}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        console.print(f"[bold red]Erro:[/bold red] Não foi possível buscar {moedas}. {e}")
        return None

def exibir_tabela(dados):
    """Renderiza tabela de cotações."""
    table = Table(title="🚀 Monitor de Cotações", box=box.DOUBLE_EDGE, header_style="bold cyan")
    
    table.add_column("Par", style="yellow")
    table.add_column("Nome")
    table.add_column("Preço (Venda)", justify="right", style="green")
    table.add_column("Var. %", justify="right")
    table.add_column("Data", justify="right", style="dim")

    for key, info in dados.items():
        var = float(info['pctChange'])
        cor = "green" if var >= 0 else "red"
        seta = "▲" if var >= 0 else "▼"
        
        table.add_row(
            info['code'] + "/" + info['codein'],
            info['name'],
            f"R$ {float(info['bid']):.2f}",
            f"[{cor}]{seta} {var}%[/{cor}]",
            info['create_date']
        )
    console.print(table)

def calcular_conversao(dados, valor_entrada):
    """Exibe o valor convertido para cada moeda encontrada."""
    console.print(Panel(f"[bold]Conversão de valor: {valor_entrada}[/bold]", style="blue"))
    
    for key, info in dados.items():
        cotacao = float(info['bid'])
        convertido = valor_entrada * cotacao
        moeda_origem = info['code']
        moeda_destino = info['codein']
        
        # CORREÇÃO AQUI: Usando [/] para fechar tags de forma segura
        console.print(
            f"💰 [bold]{valor_entrada} {moeda_origem}[/] equivale a "
            f"[bold green]{convertido:.2f} {moeda_destino}[/] "
            f"(Cotação: {cotacao})"
        )

def main():
    # Configuração do Argparse
    parser = argparse.ArgumentParser(description="CLI de Cotação de Moedas e Cripto")
    parser.add_argument("pares", nargs="?", default="USD-BRL,EUR-BRL,BTC-BRL", 
                        help="Pares de moeda separados por vírgula (ex: USD-BRL,ETH-BRL)")
    parser.add_argument("-v", "--valor", type=float, 
                        help="Valor para converter (multiplica pela cotação atual)")
    
    args = parser.parse_args()
    
    # Execução
    dados = buscar_cotacao(args.pares)
    
    if dados:
        if args.valor:
            calcular_conversao(dados, args.valor)
        else:
            exibir_tabela(dados)

if __name__ == "__main__":
    main()
