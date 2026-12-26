from scripts.fetch_items import fetch_items
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics.pairwise import cosine_similarity


def get_available_items():

    items = fetch_items()

    available_items = [
        item for item in items
        if item["availability"] == 1
    ]

    return available_items


def check_missing_categories(items):

    missing_items = [
        item for item in items
        if item["category_name"] is None
    ]

    print("Items with Missing Category:", len(missing_items))

    for item in missing_items:
        print(item["item_name"])


def check_category_counts(items):

    category_counts = {}

    for item in items:
        category = item["category_name"]

        if category in category_counts:
            category_counts[category] += 1
        else:
            category_counts[category] = 1

    print("\nCategory-wise Available Items:")

    for category, count in category_counts.items():
        print(category, ":", count)


def encode_categories(items):

    categories = [
        [item["category_name"]]
        for item in items
    ]

    encoder = OneHotEncoder(sparse_output=False)

    encoded_data = encoder.fit_transform(categories)

    print("\nEncoded Categories:")
    print(encoder.get_feature_names_out(["category"]))

    print("\nEncoded Data (First 5 Items):")
    print(encoded_data[:5])

    return encoded_data


def calculate_similarity(encoded_data):

    similarity_matrix = cosine_similarity(encoded_data)

    print("\nSimilarity Matrix:")
    print(similarity_matrix[:5, :5])

    return similarity_matrix


# Recommendation Function

def recommend_items(item_id, items, similarity_matrix):

    item_indices = [
        index for index, item in enumerate(items)
        if item["item_id"] == item_id
    ]

    if not item_indices:
        return []

    item_index = item_indices[0]

    scores = list(enumerate(similarity_matrix[item_index]))

    scores = [
        (index, score)
        for index, score in scores
        if index != item_index
    ]

    scores.sort(key=lambda x: x[1], reverse=True)

    recommended_items = []

    for index, score in scores[:5]:
        recommended_items.append(items[index])

    return recommended_items


# Testing Section

if __name__ == "__main__":

    items = get_available_items()

    print("Total Available Items:", len(items))

    if items:

        check_missing_categories(items)

        check_category_counts(items)

        encoded_data = encode_categories(items)

        similarity_matrix = calculate_similarity(encoded_data)

        # Test Recommendation

        test_item_id = items[0]["item_id"]

        recommendations = recommend_items(
            test_item_id,
            items,
            similarity_matrix
        )

        print("\nRecommendations:")

        for item in recommendations:
            print(item["item_name"], "-", item["category_name"])

        # Test 1: Invalid Item ID

        recommendations = recommend_items(
            9999,
            items,
            similarity_matrix
        )

        print("\nInvalid ID Test:", recommendations)

        # Test 2: Unavailable Item ID

        all_items = fetch_items()

        unavailable_items = [
            item for item in all_items
            if item["availability"] != 1
        ]

        if unavailable_items:

            unavailable_id = unavailable_items[0]["item_id"]

            result = recommend_items(
                unavailable_id,
                items,
                similarity_matrix
            )

            print("\nUnavailable Item Test:", result)

        else:

            print("\nNo unavailable items found.")

    else:

        print("No available items found.")
