#include <iostream>
#include <string>
#include <cmath>
#include <charconv>
#include <stdexcept>

using namespace std;

class JavaScanner
{
    std::istream *in;

public:
    JavaScanner() : in(&std::cin) {}
    explicit JavaScanner(std::istream &stream) : in(&stream) {}

    int nextInt()
    {
        int val = 0;
        if (!(*in >> val))
            throw std::runtime_error("Expected an integer token");
        return val;
    }

    double nextDouble()
    {
        double val = 0.0;
        if (!(*in >> val))
            throw std::runtime_error("Expected a numeric token");
        return val;
    }

    std::string next()
    {
        std::string token;
        if (!(*in >> token))
            throw std::runtime_error("Expected an input token");
        return token;
    }

    std::string nextLine()
    {
        std::string s;
        if (!std::getline(*in, s))
            throw std::runtime_error("Expected an input line");
        if (!s.empty() && s.back() == '\r')
            s.pop_back();
        return s;
    }
};

template <typename T>
std::string java_float_to_str(T value)
{
    if (std::isnan(value))
        return "NaN";
    if (std::isinf(value))
        return std::signbit(value) ? "-Infinity" : "Infinity";
    const auto magnitude = std::abs(value);
    const bool scientific = magnitude != 0 && (magnitude < 1e-3 || magnitude >= 1e7);
    char buffer[64];
    const auto format = scientific ? std::chars_format::scientific : std::chars_format::fixed;
    const auto result = std::to_chars(buffer, buffer + sizeof(buffer), value, format);
    std::string text(buffer, result.ptr);
    const auto exponent = text.find('e');
    std::string mantissa = text.substr(0, exponent);
    if (mantissa.find('.') == std::string::npos)
        mantissa += ".0";
    if (scientific)
        return mantissa + "E" + std::to_string(std::stoi(text.substr(exponent + 1)));
    return mantissa;
}

inline char java_char_at(const std::string &text, int index)
{
    return text.at(index);
}

int main()
{
    double num1;
    double num2;
    JavaScanner sc = JavaScanner(std::cin);
    (std::cout << std::boolalpha << "Enter the numbers:" << std::endl);
    num1 = sc.nextDouble();
    num2 = sc.nextDouble();
    (std::cout << std::boolalpha << "Enter the operator (+, -, *, /):" << std::endl);
    char java_operator_0 = java_char_at(sc.next(), 0);
    double result;
    {
        const auto java_switch_value_1 = java_operator_0;
        int java_switch_case_2 = -1;
        if (java_switch_value_1 == '+')
            java_switch_case_2 = 0;
        else if (java_switch_value_1 == '-')
            java_switch_case_2 = 1;
        else if (java_switch_value_1 == '*')
            java_switch_case_2 = 2;
        else if (java_switch_value_1 == '/')
            java_switch_case_2 = 3;
        switch (java_switch_case_2)
        {
        case 0:
            result = (num1 + num2);
            break;
        case 1:
            result = (num1 - num2);
            break;
        case 2:
            result = (num1 * num2);
            break;
        case 3:
            if ((num2 == 0))
            {
                (std::cout << std::boolalpha << "Division by zero is not allowed." << std::endl);
                return 0;
            }
            result = (num1 / num2);
            break;
        default:
            (std::cout << std::boolalpha << "Invalid operator." << std::endl);
            return 0;
            ;
        }
    }
    (std::cout << std::boolalpha << "The final result:" << std::endl);
    (std::cout << std::boolalpha << java_float_to_str(num1) << " " << java_operator_0 << " " << java_float_to_str(num2) << " = " << java_float_to_str(result) << std::endl);
    return 0;
}
