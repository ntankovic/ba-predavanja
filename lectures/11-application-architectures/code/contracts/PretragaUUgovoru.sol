// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

// NASTAVNI PRIMJER: koliko gasa troši pretraga naziva u samom ugovoru.
// Nije dio registra; pokazuje zašto pretraga pripada izvan blockchaina.
contract PretragaUUgovoru {
    string[] public nazivi;

    function dodaj(string[] calldata novi) external {
        for (uint256 i = 0; i < novi.length; i++) nazivi.push(novi[i]);
    }

    // Vraća redni broj (od 1) prvog rada s točno tim nazivom, ili 0.
    function pronadi(string calldata naziv) external view returns (uint256) {
        bytes32 trazeno = keccak256(bytes(naziv));
        for (uint256 i = 0; i < nazivi.length; i++) {
            if (keccak256(bytes(nazivi[i])) == trazeno) return i + 1;
        }
        return 0;
    }
}
