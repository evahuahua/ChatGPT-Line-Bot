import opencc
import re

s2t_converter = opencc.OpenCC('s2t')
t2s_converter = opencc.OpenCC('t2s')


def get_role_and_content(response: str):
    role = response['choices'][0]['message']['role']
    content = response['choices'][0]['message']['content'].strip()
    content = s2t_converter.convert(content)
    return role, content


def convert_stock_text_to_table(raw_text: str):
    normalized_text = raw_text.replace('\\n', '\n')
    lines = [line.strip() for line in normalized_text.split('\n') if line.strip()]

    rows = []
    for line in lines:
        if '：' in line:
            product_part, detail = line.split('：', 1)
        elif ':' in line:
            product_part, detail = line.split(':', 1)
        else:
            product_part, detail = line, ''

        products = [item.strip(' 、，,。') for item in re.split(r'[、，,]', product_part) if item.strip(' 、，,。')]
        products = [item for item in products if not item.startswith('就是')]
        if not products:
            continue

        due_dates = re.findall(r'\d{4}/\d{1,2}|\d{1,2}-\d{1,2}月|\d{1,2}月|\d{8}', detail)
        qty_match = re.search(r'(?:先拿|拿|留|配|用|給)?\s*(\d+)\s*(盒|組|瓶|包|份|箱|入)', detail)
        quantity = qty_match.group(0) if qty_match else ''

        target = ''
        if '電商' in detail:
            target = '電商'
        elif '員購' in detail or '員工購' in detail:
            target = '員購'
        elif '業務' in detail:
            target = '業務'
        elif '廣告交換' in detail:
            target = '廣告交換'

        if not detail:
            detail = line

        for product in products:
            rows.append({
                'product': product,
                'target': target,
                'due_date': '、'.join(due_dates),
                'quantity': quantity,
                'note': detail.strip()
            })

    if not rows:
        return '無法解析內容，請確認格式是否包含商品與描述。'

    header = '| 商品 | 留貨對象/用途 | 到期日 | 數量 | 備註 |\n|---|---|---|---|---|'
    body = '\n'.join([
        f"| {row['product']} | {row['target']} | {row['due_date']} | {row['quantity']} | {row['note']} |"
        for row in rows
    ])
    return f'{header}\n{body}'
