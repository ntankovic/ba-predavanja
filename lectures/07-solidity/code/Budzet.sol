// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

contract Budzet {
    uint256 public saldo = 100;
    mapping(address => uint256) public primljeno;

    event Isplata(address indexed primatelj, uint256 iznos);

    function isplati(address primatelj, uint256 iznos) external {
        require(iznos <= saldo, "nedovoljno sredstava");
        saldo -= iznos;
        primljeno[primatelj] += iznos;
        emit Isplata(primatelj, iznos);
    }
}
