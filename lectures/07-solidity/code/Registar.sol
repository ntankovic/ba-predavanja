// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

interface IRegistar {
    function registriraj(bytes32 sazetak, string calldata naziv)
        external returns (uint256 id);
    function prenesi(uint256 id, address noviVlasnik) external;
    function vlasnikRada(uint256 id) external view returns (address);
}

contract Registar is IRegistar {
    struct Rad {
        address vlasnik;
        bytes32 sazetak;
        string naziv;
        uint256 vrijeme;
    }

    mapping(uint256 => Rad) public radovi;
    mapping(bytes32 => uint256) public idPoSazetku;
    uint256 public brojRadova;

    event Registriran(uint256 indexed id, address indexed vlasnik, bytes32 sazetak);
    event Prenesen(uint256 indexed id, address indexed od, address indexed na);

    error VecRegistriran(bytes32 sazetak, uint256 id);
    error NisiVlasnik(uint256 id, address pozivatelj);
    error NepostojeciRad(uint256 id);

    modifier samoVlasnik(uint256 id) {
        require(
            radovi[id].vlasnik == msg.sender,
            NisiVlasnik(id, msg.sender)
        );
        _;
    }

    function registriraj(bytes32 sazetak, string calldata naziv)
        external returns (uint256 id)
    {
        require(
            idPoSazetku[sazetak] == 0,
            VecRegistriran(sazetak, idPoSazetku[sazetak])
        );
        id = ++brojRadova;
        radovi[id] = Rad(msg.sender, sazetak, naziv, block.timestamp);
        idPoSazetku[sazetak] = id;
        emit Registriran(id, msg.sender, sazetak);
    }

    function prenesi(uint256 id, address noviVlasnik)
        external samoVlasnik(id)
    {
        radovi[id].vlasnik = noviVlasnik;
        emit Prenesen(id, msg.sender, noviVlasnik);
    }

    function vlasnikRada(uint256 id) external view returns (address) {
        require(id != 0 && id <= brojRadova, NepostojeciRad(id));
        return radovi[id].vlasnik;
    }
}
