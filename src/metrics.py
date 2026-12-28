import pandas as pd

def pedidos_concluidos(df):
    return df[df['status'] == 'concluido'].copy()

def receita_total(df):
    validos = pedidos_concluidos(df)
    return float(validos['receita'].sum())

def total_pedidos(df):
    return pedidos_concluidos(df)['pedido_id'].nunique()

def produtos_vendidos(df):
    return int(pedidos_concluidos(df)['quantidade'].sum())

def clientes_unicos(df):
    return pedidos_concluidos(df)['cliente_id'].nunique()

def ticket_medio(df):
    pedidos = total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return receita_total(df) / pedidos

def taxa_cancelamento(df):
    total = df['pedido_id'].nunique()
    cancelados = df.loc[
        df['status'] == 'cancelado', 'pedido_id'
    ].nunique()
    return (cancelados / total * 100) if total else 0.0

def receita_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    validos = pedidos_concluidos(df)
    return (validos.groupby('mes', as_index=False)['receita']
            .sum()
            .sort_values('mes'))

def receita_media_por_cliente(df: pd.DataFrame) -> float:
    return receita_total(df) / clientes_unicos(df) if clientes_unicos(df) > 0 else 0.0

def produto_mais_vendido(df: pd.DataFrame) -> dict:
    validos = pedidos_concluidos(df)
    if validos.empty:
        return {"produto": None, "quantidade": 0}
    totais = validos.groupby("produto")["quantidade"].sum()
    produto = totais.idxmax()
    return {"produto": produto, "quantidade": int(totais.loc[produto])}

def produto_menos_vendido(df: pd.DataFrame) -> dict:
    validos = pedidos_concluidos(df)
    if validos.empty:
        return {"produto": None, "quantidade": 0}
    totais = validos.groupby("produto")["quantidade"].sum()
    produto = totais.idxmin()
    return {"produto": produto, "quantidade": int(totais.loc[produto])}