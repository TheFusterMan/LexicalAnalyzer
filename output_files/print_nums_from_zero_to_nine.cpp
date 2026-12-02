#include <iostream>
#include <cmath>

using namespace std;

// Package: com.company

int main() {
    [[maybe_unused]] const int MAX = 100;
    for (int i = 0; (i < 10); i = (i + 1)) {
        (std::cout << std::boolalpha << i << std::endl);
    }
    int x = 0;
    do {
        x = (x + 1);
    } while ((x < 5));
    return 0;
}
