import random

TTL = 50  # время жизни записи для TLRU (в шагах)


def victim(p, cache, seq, t, last, cnt, ref, hist, born, n):
    """Выбирает, какую запись удалить из кэша.
    p     - название алгоритма
    cache - список ключей в кэше (в порядке добавления)
    seq   - вся последовательность запросов
    t     - номер текущего запроса
    last  - когда ключ использовали в последний раз
    cnt   - сколько раз ключ использовали, пока он в кэше
    ref   - бит обращения (для Second Chance)
    hist  - все моменты обращения к ключу (для LRU-K)
    born  - когда ключ добавили в кэш (для TLRU)
    n     - размер кэша"""
    once = [x for x in cache if cnt[x] == 1]   # использовали 1 раз (для 2Q, SLRU)
    rest = [x for x in cache if cnt[x] > 1]    # использовали повторно

    if p == "Random": return random.choice(cache)        # случайная
    if p == "FIFO":   return cache[0]                    # очередь: самая старая
    if p == "LIFO":   return cache[-1]                   # стек: самая новая
    if p == "LRU":    return min(cache, key=last.get)    # давно не использовали
    if p == "MRU":    return max(cache, key=last.get)    # использовали последней
    if p == "LFU":                                       # реже всего использовали
        return min(cache, key=lambda x: (cnt[x], last[x]))

    if p == "Belady":                                    # нужна позже всех (идеал)
        nxt = lambda x: seq.index(x, t + 1) if x in seq[t + 1:] else 10**9
        return max(cache, key=nxt)

    if p == "Second Chance":                             # FIFO + второй шанс
        while ref[cache[0]]:                             # если бит = 1:
            ref[cache[0]] = 0                            #   сбрасываем бит
            cache.append(cache.pop(0))                   #   и в конец очереди
        return cache[0]

    if p == "2Q":                                        # новые в очереди, повторные в LRU
        if once and (len(once) > n // 4 or not rest): return once[0]
        return min(rest, key=last.get)

    if p == "SLRU":                                      # сначала "пробные", потом "защищённые"
        return min(once or rest, key=last.get)

    if p == "TLRU":                                      # сначала просроченные, иначе LRU
        old = [x for x in cache if t - born[x] > TTL]
        return old[0] if old else min(cache, key=last.get)

    if p == "LRU-K":                                     # смотрим на 2-е с конца обращение
        f = lambda x: (1, hist[x][-2]) if len(hist[x]) >= 2 else (0, hist[x][0])
        return min(cache, key=f)


def run(seq, n, p):
    """Прогоняет запросы через кэш размера n, возвращает долю попаданий (hit ratio)"""
    cache, last, cnt, ref, hist, born = [], {}, {}, {}, {}, {}
    hits = 0
    for t, k in enumerate(seq):
        hist.setdefault(k, []).append(t)
        if k in cache and p == "TLRU" and t - born[k] > TTL:
            cache.remove(k)                    # запись устарела
        if k in cache:                         # cache hit - попадание
            hits += 1; cnt[k] += 1; last[k] = t; ref[k] = 1
            continue
        if len(cache) == n:                    # cache miss - промах, места нет
            cache.remove(victim(p, cache, seq, t, last, cnt, ref, hist, born, n))
        cache.append(k); cnt[k] = 1; last[k] = t; ref[k] = 0; born[k] = t
    return hits / len(seq)


def clock(seq, n):
    """Clock: ключи по кругу (keys), у каждого бит (ref), hand - 'стрелка'"""
    keys, ref, hand, hits = [], [], 0, 0
    for k in seq:
        if k in keys:                          # попадание
            hits += 1; ref[keys.index(k)] = 1
        elif len(keys) < n:                    # есть место
            keys.append(k); ref.append(0)
        else:                                  # крутим стрелку, пока не найдём бит 0
            while ref[hand]:
                ref[hand] = 0; hand = (hand + 1) % n
            keys[hand] = k; ref[hand] = 0; hand = (hand + 1) % n
    return hits / len(seq)


if __name__ == "__main__":
    random.seed(1)
    # тест: 80% запросов идут к 10 "горячим" ключам, остальные - к 90 редким
    seq = [random.randrange(10) if random.random() < 0.8 else random.randrange(10, 100)
           for _ in range(1000)]
    n = 15                                     # размер кэша
    for p in ["Random", "FIFO", "LIFO", "LRU", "MRU", "LFU", "Belady",
              "Second Chance", "2Q", "SLRU", "TLRU", "LRU-K"]:
        print(f"{p:15}{run(seq, n, p) * 100:5.1f}%")
    print(f"{'Clock':15}{clock(seq, n) * 100:5.1f}%")
    # проверка на учебном примере: FIFO=25%, LRU=16.7%, Belady=41.7%
    s = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
    print([round(run(s, 3, a) * 100, 1) for a in ("FIFO", "LRU", "Belady")])
