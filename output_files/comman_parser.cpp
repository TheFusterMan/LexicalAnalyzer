#include <iostream>
#include <string>

using namespace std;

int main() {
    string cmd = "start";
    {
        const auto java_switch_value_0 = std::string(cmd);
        int java_switch_case_1 = -1;
        if (java_switch_value_0 == "init") java_switch_case_1 = 0;
        else if (java_switch_value_0 == "start") java_switch_case_1 = 1;
        else if (java_switch_value_0 == "run") java_switch_case_1 = 2;
        else if (java_switch_value_0 == "stop") java_switch_case_1 = 3;
        switch (java_switch_case_1) {
            case 0:
                (std::cout << std::boolalpha << 1 << std::endl);
                break;
            case 1:
            case 2:
                (std::cout << std::boolalpha << 2 << std::endl);
                break;
            case 3:
                (std::cout << std::boolalpha << 3 << std::endl);
                break;
            default:
                (std::cout << std::boolalpha << 0 << std::endl);
                ;
        }
    }
    return 0;
}
