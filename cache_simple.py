# Алгоритмы вытеснения кэша. Каждый алгоритм - отдельная простая функция.
# requests - список запросов (какие данные просят), size - размер кэша.
# Функция возвращает, сколько раз нужное уже лежало в кэше (попадания).
import random


def rand(requests, size):
    """Random: удаляем случайную запись"""
    cache, hits = [], 0
    for x in requests:
        if x in cache:
            hits += 1
        else:
            if len(cache) == size:
                cache.remove(random.choice(cache))
            cache.append(x)
    return hits


def fifo(requests, size):
    """FIFO (очередь): удаляем самую старую запись"""
    cache, hits = [], 0
    for x in requests:
        if x in cache:
            hits += 1
        else:
            if len(cache) == size:
                cache.pop(0)          # первый в списке = самый старый
            cache.append(x)
    return hits


def lifo(requests, size):
    """LIFO (стек): удаляем самую новую запись"""
    cache, hits = [], 0
    for x in requests:
        if x in cache:
            hits += 1
        else:
            if len(cache) == size:
                cache.pop()           # последний в списке = самый новый
            cache.append(x)
    return hits


def lru(requests, size):
    """LRU: удаляем ту, которую давно не использовали"""
    cache, hits = [], 0
    for x in requests:
        if x in cache:
            hits += 1
            cache.remove(x)
            cache.append(x)           # использовали - переносим в конец
        else:
            if len(cache) == size:
                cache.pop(0)          # в начале лежит давно не использованная
            cache.append(x)
    return hits


def mru(requests, size):
    """MRU: удаляем ту, которую использовали последней"""
    cache, hits = [], 0
    for x in requests:
        if x in cache:
            hits += 1
            cache.remove(x)
            cache.append(x)
        else:
            if len(cache) == size:
                cache.pop()           # в конце лежит последняя использованная
            cache.append(x)
    return hits


def lfu(requests, size):
    """LFU: удаляем ту, которую использовали реже всего"""
    cache, count, hits = [], {}, 0    # count - сколько раз использовали
    for x in requests:
        if x in cache:
            hits += 1
            count[x] += 1
        else:
            if len(cache) == size:
                worst = min(cache, key=lambda k: count[k])
                cache.remove(worst)
            cache.append(x)
            count[x] = 1
    return hits


def belady(requests, size):
    """Белади: удаляем ту, которая понадобится позже всех (идеал, знает будущее)"""
    cache, hits = [], 0
    for i, x in enumerate(requests):
        if x in cache:
            hits += 1
        else:
            if len(cache) == size:
                future = requests[i + 1:]
                def when(k):          # через сколько шагов k понадобится снова
                    return future.index(k) if k in future else 10**9
                cache.remove(max(cache, key=when))
            cache.append(x)
    return hits


def second_chance(requests, size):
    """Second Chance: как FIFO, но у использованной записи есть второй шанс"""
    cache, bit, hits = [], {}, 0      # bit = 1, если запись использовали
    for x in requests:
        if x in cache:
            hits += 1
            bit[x] = 1
        else:
            if len(cache) == size:
                while bit[cache[0]] == 1:        # у первой есть шанс?
                    bit[cache[0]] = 0            # забираем шанс
                    cache.append(cache.pop(0))   # и отправляем в конец
                cache.pop(0)                     # шанса нет - удаляем
            cache.append(x)
            bit[x] = 0
    return hits


def clock(requests, size):
    """Clock: то же, но записи по кругу и стрелка (hand) ходит по кругу"""
    keys, bit, hand, hits = [], [], 0, 0
    for x in requests:
        if x in keys:
            hits += 1
            bit[keys.index(x)] = 1
        elif len(keys) < size:
            keys.append(x)
            bit.append(0)
        else:
            while bit[hand] == 1:                # крутим стрелку
                bit[hand] = 0
                hand = (hand + 1) % size
            keys[hand] = x                       # заменяем запись под стрелкой
            bit[hand] = 0
            hand = (hand + 1) % size
    return hits


def two_q(requests, size):
    """2Q: новые записи лежат в очереди (new), повторно запрошенные - в списке LRU (popular)"""
    new, popular, hits = [], [], 0
    for x in requests:
        if x in popular:
            hits += 1
            popular.remove(x)
            popular.append(x)
        elif x in new:
            hits += 1
            new.remove(x)             # запросили второй раз - в popular
            popular.append(x)
        else:
            if len(new) + len(popular) == size:
                if len(new) > size // 4 or not popular:
                    new.pop(0)        # новых слишком много - удаляем старую новую
                else:
                    popular.pop(0)
            new.append(x)
    return hits


def slru(requests, size):
    """SLRU: два сегмента LRU - пробный (probation) и защищённый (protected)"""
    probation, protected, hits = [], [], 0
    limit = max(1, size // 2)         # размер защищённого сегмента
    for x in requests:
        if x in protected:
            hits += 1
            protected.remove(x)
            protected.append(x)
        elif x in probation:
            hits += 1
            probation.remove(x)       # использовали повторно - в защищённый
            protected.append(x)
            if len(protected) > limit:
                probation.append(protected.pop(0))   # лишнее назад в пробный
        else:
            if len(probation) + len(protected) == size:
                if probation:
                    probation.pop(0)  # удаляем всегда из пробного
                else:
                    protected.pop(0)
            probation.append(x)
    return hits


def tlru(requests, size, ttl=50):
    """TLRU: LRU + время жизни (ttl). Старше ttl шагов - запись устарела"""
    cache, born, hits = [], {}, 0     # born - когда запись добавили
    for i, x in enumerate(requests):
        if x in cache and i - born[x] > ttl:
            cache.remove(x)           # устарела - считаем, что её нет
        if x in cache:
            hits += 1
            cache.remove(x)
            cache.append(x)
        else:
            if len(cache) == size:
                old = [k for k in cache if i - born[k] > ttl]
                cache.remove(old[0] if old else cache[0])   # сначала устаревшие
            cache.append(x)
            born[x] = i
    return hits


def lru_k(requests, size):
    """LRU-K (K=2): смотрим на предпоследнее обращение. Кого использовали 1 раз - удаляем первыми"""
    cache, times, hits = [], {}, 0    # times - когда обращались к записи
    for i, x in enumerate(requests):
        times.setdefault(x, []).append(i)
        if x in cache:
            hits += 1
        else:
            if len(cache) == size:
                def score(k):
                    t = times[k]
                    return (1, t[-2]) if len(t) >= 2 else (0, t[0])
                cache.remove(min(cache, key=score))
            cache.append(x)
    return hits


# ---------- Проверка ----------
algorithms = [("Random", rand), ("FIFO", fifo), ("LIFO", lifo), ("LRU", lru),
              ("MRU", mru), ("LFU", lfu), ("Белади", belady),
              ("Second Chance", second_chance), ("Clock", clock),
              ("2Q", two_q), ("SLRU", slru), ("TLRU", tlru), ("LRU-K", lru_k)]

random.seed(1)
# Тест 1: 80% запросов идут к 10 популярным данным из 100
hot = [random.randrange(10) if random.random() < 0.8 else random.randrange(10, 100)
       for _ in range(1000)]
# Тест 2: данные 0..11 просят по кругу (кэш на 10 - не хватает на всех)
cycle = [i % 12 for i in range(1000)]

print(f"{'Алгоритм':15}{'Популярные':>12}{'По кругу':>12}")
for name, f in algorithms:
    a = f(hot, 15) / len(hot) * 100
    b = f(cycle, 10) / len(cycle) * 100
    print(f"{name:15}{a:11.1f}%{b:11.1f}%")
