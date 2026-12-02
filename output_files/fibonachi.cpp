#include <iostream>
#include <string>

using namespace std;

int main() {
    int n1 = 0;
    int n2 = 1;
    int n3;
    int i;
    int count = 20;
    (std::cout << std::boolalpha << n1 << " " << n2);
    for (i = 2; (i < count); ++i) {
        n3 = (n1 + n2);
        (std::cout << std::boolalpha << " " << n3);
        n1 = n2;
        n2 = n3;
    }
    return 0;
}
