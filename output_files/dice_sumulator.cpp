#include <iostream>
#include <string>
#include <cstdint>
#include <random>
#include <stdexcept>

using namespace std;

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

class JavaRandom {
    static constexpr std::uint64_t multiplier = 0x5DEECE66DULL;
    static constexpr std::uint64_t mask = (1ULL << 48) - 1;
    std::uint64_t state;

    std::uint32_t next31() {
        state = (state * multiplier + 11) & mask;
        return static_cast<std::uint32_t>(state >> 17);
    }

public:
    JavaRandom() : JavaRandom(std::random_device{}()) {}
    explicit JavaRandom(std::uint64_t seed) : state((seed ^ multiplier) & mask) {}

    int nextInt(int bound) {
        if (bound <= 0) throw std::invalid_argument("Random bound must be positive");
        const auto limit = static_cast<std::uint32_t>(bound);
        if ((limit & (limit - 1)) == 0)
            return static_cast<int>((static_cast<std::uint64_t>(limit) * next31()) >> 31);
        std::uint32_t bits, value;
        do {
            bits = next31();
            value = bits % limit;
        } while (bits - value + limit - 1 >= (1U << 31));
        return static_cast<int>(value);
    }
};

// Package: com.company

int main() {
    JavaScanner input = JavaScanner(std::cin);
    (std::cout << std::boolalpha << "Enter the no of dice :");
    int User_input = input.nextInt();
    JavaRandom ran = JavaRandom();
    (std::cout << std::boolalpha << "Hey User!you Rolled" << std::endl);
    int Total = 0;
    int Computer_input = 0;
    for (int i = 0; (i < User_input); i++) {
        Computer_input = (ran.nextInt(6) + 1);
        Total = (Total + Computer_input);
        (std::cout << std::boolalpha << Computer_input);
        (std::cout << std::boolalpha << " ");
    }
    (std::cout << std::boolalpha << " total " << Total << std::endl);
    (std::cout << std::boolalpha << " " << std::endl);
    return 0;
}
