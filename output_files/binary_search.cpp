#include <iostream>
#include <string>
#include <vector>
#include <memory>
#include <initializer_list>
#include <stdexcept>
#include <type_traits>

using namespace std;

struct JavaArraySizes {
    std::vector<int> values;

    JavaArraySizes(std::initializer_list<int> sizes) : values(sizes) {
        for (int size : values) {
            if (size < 0) throw std::length_error("Negative array size");
        }
    }
};

template <typename T> class JavaArray;
template <typename T> struct IsJavaArray : std::false_type {};
template <typename T> struct IsJavaArray<JavaArray<T>> : std::true_type {};

template <typename T>
class JavaArray {
    std::shared_ptr<std::vector<T>> data;

    void check_data() const {
        if (!data) throw std::runtime_error("Null array reference");
    }

public:
    JavaArray() = default;

    explicit JavaArray(int size) {
        if (size < 0) throw std::length_error("Negative array size");
        data = std::make_shared<std::vector<T>>(size);
    }

    JavaArray(std::initializer_list<T> values)
        : data(std::make_shared<std::vector<T>>(values)) {}

    explicit JavaArray(const JavaArraySizes& sizes, std::size_t dimension = 0)
        : JavaArray(sizes.values.at(dimension)) {
        if constexpr (IsJavaArray<T>::value) {
            if (dimension + 1 < sizes.values.size()) {
                for (auto& item : *data) item = T(sizes, dimension + 1);
            }
        }
    }

    int length() const {
        check_data();
        return static_cast<int>(data->size());
    }

    typename std::vector<T>::reference operator[](int index) const {
        check_data();
        return data->at(index);
    }

    bool operator==(const JavaArray& other) const { return data == other.data; }
    bool operator!=(const JavaArray& other) const { return data != other.data; }
};

class JavaScanner {
    std::istream* in;

public:
    JavaScanner() : in(&std::cin) {}
    explicit JavaScanner(std::istream& stream) : in(&stream) {}

    int nextInt() {
        int val = 0;
        if (!(*in >> val)) throw std::runtime_error("Expected an integer token");
        return val;
    }

    double nextDouble() {
        double val = 0.0;
        if (!(*in >> val)) throw std::runtime_error("Expected a numeric token");
        return val;
    }

    std::string next() {
        std::string token;
        if (!(*in >> token)) throw std::runtime_error("Expected an input token");
        return token;
    }

    std::string nextLine() {
        std::string s;
        if (!std::getline(*in, s)) throw std::runtime_error("Expected an input line");
        if (!s.empty() && s.back() == '\r') s.pop_back();
        return s;
    }
};

int main() {
    int counter;
    int num;
    int item;
    JavaArray<int> array;
    int first;
    int last;
    int middle;
    JavaScanner input = JavaScanner(std::cin);
    (std::cout << std::boolalpha << "Enter number of elements:" << std::endl);
    num = input.nextInt();
    array = JavaArray<int>(JavaArraySizes{num});
    (std::cout << std::boolalpha << "Enter " << num << " integers" << std::endl);
    for (counter = 0; (counter < num); counter++) {
        array[counter] = input.nextInt();
    }
    (std::cout << std::boolalpha << "Enter the search value:" << std::endl);
    item = input.nextInt();
    first = 0;
    last = (num - 1);
    middle = ((first + last) / 2);
    while ((first <= last)) {
        if ((array[middle] < item)) {
            first = (middle + 1);
        } else {
            if ((array[middle] == item)) {
                (std::cout << std::boolalpha << item << " found at location " << (middle + 1) << "." << std::endl);
                break;
            } else {
                last = (middle - 1);
            }
        }
        middle = ((first + last) / 2);
    }
    if ((first > last)) {
        (std::cout << std::boolalpha << item << " is not found.\n" << std::endl);
    }
    return 0;
}
