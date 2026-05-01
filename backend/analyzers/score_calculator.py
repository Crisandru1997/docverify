def calculate_score(critical, warnings):
    score = 100
    for item in critical:
        score -= item.get('deduction', 25)
    for item in warnings:
        score -= item.get('deduction', 10)
    return max(0, min(100, score))


def strip_deductions(items):
    return [{'label': i['label'], 'desc': i['desc']} for i in items]
