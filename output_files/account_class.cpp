#include <iostream>
#include <string>
#include <cmath>
#include <charconv>

using namespace std;

template <typename T>
std::string java_float_to_str(T value) {
    if (std::isnan(value)) return "NaN";
    if (std::isinf(value)) return std::signbit(value) ? "-Infinity" : "Infinity";
    const auto magnitude = std::abs(value);
    const bool scientific = magnitude != 0 && (magnitude < 1e-3 || magnitude >= 1e7);
    char buffer[64];
    const auto format = scientific ? std::chars_format::scientific : std::chars_format::fixed;
    const auto result = std::to_chars(buffer, buffer + sizeof(buffer), value, format);
    std::string text(buffer, result.ptr);
    const auto exponent = text.find('e');
    std::string mantissa = text.substr(0, exponent);
    if (mantissa.find('.') == std::string::npos) mantissa += ".0";
    if (scientific) return mantissa + "E" + std::to_string(std::stoi(text.substr(exponent + 1)));
    return mantissa;
}

// --- Прототипы функций ---
int getCustomerNumber();
int getPinNumber();
double getCheckingBalance();
double getSavingBalance();
void calcCheckingWithdraw(double amount);
void calcSavingWithdraw(double amount);
void calcCheckingDeposit(double amount);
void calcSavingDeposit(double amount);
void testCheckingWithdraw(double amount);
void testCheckingDeposit(double amount);

// --- Состояние (переменные) ---
int customerNumber = 12345;
int pinNumber = 6789;
double checkingBalance = 1000.0;
double savingBalance = 500.0;

int getCustomerNumber() {
    return customerNumber;
}


int getPinNumber() {
    return pinNumber;
}


double getCheckingBalance() {
    return checkingBalance;
}


double getSavingBalance() {
    return savingBalance;
}


void calcCheckingWithdraw(double amount) {
    checkingBalance -= amount;
}


void calcSavingWithdraw(double amount) {
    savingBalance -= amount;
}


void calcCheckingDeposit(double amount) {
    checkingBalance += amount;
}


void calcSavingDeposit(double amount) {
    savingBalance += amount;
}


void testCheckingWithdraw(double amount) {
    (std::cout << std::boolalpha << "Текущий баланс (Checking): " << java_float_to_str(checkingBalance) << std::endl);
    (std::cout << std::boolalpha << "Запрос на снятие: " << java_float_to_str(amount) << std::endl);
    if ((amount <= 0)) {
        (std::cout << std::boolalpha << "Ошибка: некорректная сумма." << std::endl);
    } else {
        if (((checkingBalance - amount) >= 0)) {
            calcCheckingWithdraw(amount);
            (std::cout << std::boolalpha << "Успешно. Новый баланс: " << java_float_to_str(checkingBalance) << std::endl);
        } else {
            (std::cout << std::boolalpha << "Ошибка: недостаточно средств." << std::endl);
        }
    }
}


void testCheckingDeposit(double amount) {
    (std::cout << std::boolalpha << "Текущий баланс (Checking): " << java_float_to_str(checkingBalance) << std::endl);
    (std::cout << std::boolalpha << "Запрос на пополнение: " << java_float_to_str(amount) << std::endl);
    if ((amount <= 0)) {
        (std::cout << std::boolalpha << "Ошибка: некорректная сумма." << std::endl);
    } else {
        calcCheckingDeposit(amount);
        (std::cout << std::boolalpha << "Успешно. Новый баланс: " << java_float_to_str(checkingBalance) << std::endl);
    }
}


int main() {
    (std::cout << std::boolalpha << "=== Тестирование банковского аккаунта ===" << std::endl);
    (std::cout << std::boolalpha << "Номер клиента: " << customerNumber << std::endl);
    testCheckingWithdraw(200.0);
    testCheckingWithdraw(1500.0);
    testCheckingDeposit((-50.0));
    testCheckingDeposit(500.0);
    (std::cout << std::boolalpha << "Финальный баланс: " << java_float_to_str(checkingBalance) << std::endl);
    return 0;
}
