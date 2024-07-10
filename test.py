def separate_intervals(data):
    # Trier la liste
    sorted_data = sorted(data, key=lambda x: int(x.split('.')[-1]))

    separated_intervals = []
    current_interval = [sorted_data[0]]

    for i in range(1, len(sorted_data)):
        current_value = int(sorted_data[i].split('.')[-1])
        previous_value = int(current_interval[-1].split('.')[-1])

        if current_value == previous_value + 1:
            current_interval.append(sorted_data[i])
        else:
            separated_intervals.append(current_interval)
            current_interval = [sorted_data[i]]

    separated_intervals.append(current_interval)  # Ajouter le dernier intervalle

    return separated_intervals

def main():
    # Exemple d'utilisation
    data = ['265.0.10']
    separated_intervals = separate_intervals(data)

    for interval in separated_intervals:
        print(interval)

if __name__ == "__main__":
    main()